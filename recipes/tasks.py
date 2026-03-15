import json
import ollama
from celery import shared_task
from django.core.mail import send_mail
from .models import recipe_comment
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.shortcuts import get_object_or_404


@shared_task
def generate_recipe_task(data):

    ingredients = ", ".join(data["ingredients"])
    tools = ", ".join(data["tools"])

    prompt = f"""
Generate a recipe in valid JSON only.

Ingredients: {ingredients}
Meal type: {data["meal_type"]}
Tools: {tools}
Max time: {data["max_time"]} minutes
Difficulty: {data["difficulty"]}
Mode: {data["mode"]}

Return ONLY valid JSON with this structure:

{{
  "recipeName": string,
  "difficulty": "beginner" | "intermediate" | "advanced",
  "kitchenToolsUsed": string[],
  "instructions": string[],
  "macros": {{
    "carbs": {{ "amount": number, "unit": "grams" }},
    "fats": {{ "amount": number, "unit": "grams" }},
    "proteins": {{ "amount": number, "unit": "grams" }},
    "calories": {{ "amount": number, "unit": "kcal" }}
  }},
  "preparationTime": number,
  "ingredients": [
    {{
      "name": string,
      "unit": string,
      "amount": number
    }}
  ]
}}

STRICT RULES:
1. Only use the provided kitchen tools.
1. Only use the provided kitchen ingredients.
2. Do not exceed the maximum preparation time.
3. Respect the difficulty level.
4. Mode rules:
   - "Strict": use ONLY listed ingredients, DO NOT add new ingredients.
   - "Gourmet": use the best combination of listed ingredients, DO NOT add new ingredients.
5. Instructions must be step-by-step numbered, clear, and detailed.
6. Macros must be realistic.
7. Output ONLY JSON. Absolutely no extra text or formatting.
8. Instructions must be an array of strings (string[]), explained verry well.
"""

    response = ollama.chat(
        model="gemma:2b",
        messages=[{"role": "user", "content": prompt}],
        format="json"
    )

    content = response["message"]["content"]

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"error": "AI did not return valid JSON"}




@shared_task
def moderate_comment(comment_id, comment_text, email, username):
    """
    Moderates a comment using an AI model.
    Hides the comment if classified as 'toxic' or 'hate'
    and sends an email notification to the user.
    """

    prompt = f"""
You are a comment moderation classifier.

Classify the following user comment into ONE category:
- normal
- toxic
- hate

Return ONLY valid JSON in this exact format:
{{"label":"normal"}}

Rules:
- Only JSON
- No explanations
- No extra text

Comment: {comment_text}
"""

    # Step 1: Call AI
    try:
        response = ollama.chat(
            model="gemma:2b",
            messages=[{"role": "user", "content": prompt}],
        )

        raw_output = response["message"]["content"].strip()
        print(f"[Moderation] Raw AI response: {raw_output}")

    except Exception as e:
        print(f"[Moderation] AI error: {e}")
        return "error"

    # Step 2: Parse JSON
    try:
        data = json.loads(raw_output)
        label = data.get("label", "normal").lower()

    except json.JSONDecodeError:
        print("[Moderation] Invalid JSON from AI. Defaulting to normal.")
        label = "normal"

    # Step 3: Validate label
    if label not in ["normal", "toxic", "hate"]:
        print(f"[Moderation] Invalid label '{label}', defaulting to normal")
        label = "normal"

    print(f"[Moderation] Parsed label: {label}")

    # Step 4: Hide comment if toxic or hate
    if label in ["toxic", "hate"]:
        try:
            comment = recipe_comment.objects.get(id=comment_id)
            comment.is_hidden = True
            comment.save()
            print(f"[Moderation] Comment {comment_id} hidden successfully")

        except recipe_comment.DoesNotExist:
            print(f"[Moderation] Comment {comment_id} not found")
            return label

        except Exception as e:
            print(f"[Moderation] Failed to hide comment: {e}")
            return "error"

        # Step 5: Prepare email
        subject = (
            "Your comment was removed for being inappropriate"
            if label == "toxic"
            else "Your comment was removed for hate speech"
        )

        context = {
            "username": username,
            "comment_id": comment_id,
            "comment_text": comment_text,
            "reason": "abusive language" if label == "toxic" else "hate speech",
        }

        html_content = render_to_string("recipes/comment_removed.html", context)
        plain_text_content = strip_tags(html_content)

        # Step 6: Send email
        try:
            email_message = EmailMultiAlternatives(
                subject,
                plain_text_content,
                "youn6197@gmail.com",
                [email],
            )

            email_message.attach_alternative(html_content, "text/html")
            email_message.send()

            print(f"[Moderation] Email sent to {email}")

        except Exception as e:
            print(f"[Moderation] Failed to send email: {e}")

    return label
