"""
    50 active users created.
    36 ingredients created.
    8 categories created.
    500 recipes created with ingredients.
    3746 likes created.
    2483 comments created.
    5117 ratings created.
"""

import random
from datetime import date
from django.contrib.auth import get_user_model
from django.db import transaction
from recipes.models import (
    Ingredient,
    Category,
    Recipe,
    RecipeIngredient,
    recipe_like,
    recipe_comment,
    recipe_rating,
)
from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model
from recipes.models import Ingredient, Category, Recipe, RecipeIngredient, recipe_like, recipe_comment, recipe_rating
import random
from datetime import date

User = get_user_model()

INGREDIENTS_COUNT = 40
CATEGORIES_COUNT = 10
RECIPES_COUNT = 500
MAX_INGREDIENTS_PER_RECIPE = 8
MAX_LIKES_PER_RECIPE = 15
MAX_COMMENTS_PER_RECIPE = 10
MAX_RATINGS_PER_RECIPE = 20

class Command(BaseCommand):
    help = "Seed the database with users, ingredients, recipes, likes, comments, and ratings"

    def handle(self, *args, **options):
        with transaction.atomic():
            # -----------------------------
            # USERS
            # -----------------------------
            diet_choices = ["vegan", "keto", "halal", "high_protein", "none"]
            goal_choices = ["weight_loss", "muscle_gain", "maintenance"]
            allergy_pool = ["peanuts", "gluten", "dairy", "soy", "shellfish"]

            users = []

            users_data = [
                {"first_name":"Youssef","last_name":"El Amrani","email":"youssef.elamrani@mail.com","username":"youssef_elamrani"},
                {"first_name":"Omar","last_name":"Alaoui","email":"omar.alaoui@mail.com","username":"omar_alaoui"},
                {"first_name":"Mohamed","last_name":"Bennani","email":"mohamed.bennani@mail.com","username":"mohamed_bennani"},
                {"first_name":"Hamza","last_name":"Idrissi","email":"hamza.idrissi@mail.com","username":"hamza_idrissi"},
                {"first_name":"Rachid","last_name":"Chakiri","email":"rachid.chakiri@mail.com","username":"rachid_chakiri"},
                {"first_name":"Said","last_name":"Berrada","email":"said.berrada@mail.com","username":"said_berrada"},
                {"first_name":"Karim","last_name":"Tazi","email":"karim.tazi@mail.com","username":"karim_tazi"},
                {"first_name":"Hassan","last_name":"Lahlou","email":"hassan.lahlou@mail.com","username":"hassan_lahlou"},
                {"first_name":"Yassine","last_name":"Benali","email":"yassine.benali@mail.com","username":"yassine_benali"},
                {"first_name":"Adil","last_name":"Kabbaj","email":"adil.kabbaj@mail.com","username":"adil_kabbaj"},

                {"first_name":"Samir","last_name":"Fassi","email":"samir.fassi@mail.com","username":"samir_fassi"},
                {"first_name":"Tarik","last_name":"Ouali","email":"tarik.ouali@mail.com","username":"tarik_ouali"},
                {"first_name":"Reda","last_name":"Boussaid","email":"reda.boussaid@mail.com","username":"reda_boussaid"},
                {"first_name":"Mehdi","last_name":"Amine","email":"mehdi.amine@mail.com","username":"mehdi_amine"},
                {"first_name":"Zakaria","last_name":"El Fassi","email":"zakaria.elfassi@mail.com","username":"zakaria_elfassi"},
                {"first_name":"Ayoub","last_name":"Ziani","email":"ayoub.ziani@mail.com","username":"ayoub_ziani"},
                {"first_name":"Walid","last_name":"Toumi","email":"walid.toumi@mail.com","username":"walid_toumi"},
                {"first_name":"Imad","last_name":"Khalfi","email":"imad.khalfi@mail.com","username":"imad_khalfi"},
                {"first_name":"Anas","last_name":"Boukhari","email":"anas.boukhari@mail.com","username":"anas_boukhari"},
                {"first_name":"Nabil","last_name":"Sefrioui","email":"nabil.sefrioui@mail.com","username":"nabil_sefrioui"},

                {"first_name":"Salma","last_name":"El Idrissi","email":"salma.elidrissi@mail.com","username":"salma_elidrissi"},
                {"first_name":"Sara","last_name":"Bennani","email":"sara.bennani@mail.com","username":"sara_bennani"},
                {"first_name":"Khadija","last_name":"Alaoui","email":"khadija.alaoui@mail.com","username":"khadija_alaoui"},
                {"first_name":"Fatima","last_name":"El Amrani","email":"fatima.elamrani@mail.com","username":"fatima_elamrani"},
                {"first_name":"Amina","last_name":"Berrada","email":"amina.berrada@mail.com","username":"amina_berrada"},
                {"first_name":"Nadia","last_name":"Chraibi","email":"nadia.chraibi@mail.com","username":"nadia_chraibi"},
                {"first_name":"Houda","last_name":"Tazi","email":"houda.tazi@mail.com","username":"houda_tazi"},
                {"first_name":"Meryem","last_name":"Idrissi","email":"meryem.idrissi@mail.com","username":"meryem_idrissi"},
                {"first_name":"Laila","last_name":"Benali","email":"laila.benali@mail.com","username":"laila_benali"},
                {"first_name":"Rania","last_name":"Kabbaj","email":"rania.kabbaj@mail.com","username":"rania_kabbaj"},

                {"first_name":"Soukaina","last_name":"Fassi","email":"soukaina.fassi@mail.com","username":"soukaina_fassi"},
                {"first_name":"Imane","last_name":"Ouali","email":"imane.ouali@mail.com","username":"imane_ouali"},
                {"first_name":"Zineb","last_name":"Boussaid","email":"zineb.boussaid@mail.com","username":"zineb_boussaid"},
                {"first_name":"Sanaa","last_name":"Amine","email":"sanaa.amine@mail.com","username":"sanaa_amine"},
                {"first_name":"Hajar","last_name":"El Fassi","email":"hajar.elfassi@mail.com","username":"hajar_elfassi"},
                {"first_name":"Ikram","last_name":"Ziani","email":"ikram.ziani@mail.com","username":"ikram_ziani"},
                {"first_name":"Asmae","last_name":"Toumi","email":"asmae.toumi@mail.com","username":"asmae_toumi"},
                {"first_name":"Nour","last_name":"Khalfi","email":"nour.khalfi@mail.com","username":"nour_khalfi"},
                {"first_name":"Chaimae","last_name":"Boukhari","email":"chaimae.boukhari@mail.com","username":"chaimae_boukhari"},
                {"first_name":"Wafae","last_name":"Sefrioui","email":"wafae.sefrioui@mail.com","username":"wafae_sefrioui"},

                {"first_name":"Othmane","last_name":"El Khatib","email":"othmane.elkhatib@mail.com","username":"othmane_elkhatib"},
                {"first_name":"Bilal","last_name":"El Mansouri","email":"bilal.elmansouri@mail.com","username":"bilal_elmansouri"},
                {"first_name":"Younes","last_name":"Benkirane","email":"younes.benkirane@mail.com","username":"younes_benkirane"},
                {"first_name":"Hamid","last_name":"El Gharbi","email":"hamid.elgharbi@mail.com","username":"hamid_elgharbi"},
                {"first_name":"Driss","last_name":"Lamrani","email":"driss.lamrani@mail.com","username":"driss_lamrani"},
                {"first_name":"Abdelilah","last_name":"El Malki","email":"abdelilah.elmalki@mail.com","username":"abdelilah_elmalki"},
                {"first_name":"Abdellah","last_name":"Benkaddour","email":"abdellah.benkaddour@mail.com","username":"abdellah_benkaddour"},
                {"first_name":"Mustapha","last_name":"El Ouardi","email":"mustapha.elouardi@mail.com","username":"mustapha_elouardi"},
                {"first_name":"Yahia","last_name":"Bouzidi","email":"yahia.bouzidi@mail.com","username":"yahia_bouzidi"},
                {"first_name":"Ismail","last_name":"El Haddad","email":"ismail.elhaddad@mail.com","username":"ismail_elhaddad"}
            ]

            for data in users_data:
                allergies = random.sample(allergy_pool, random.randint(0, 2))

                user = User.objects.create_user(
                    email=data["email"],
                    username=data["username"],
                    password="password123",
                    first_name=data["first_name"],
                    last_name=data["last_name"],
                    diet_type=random.choice(diet_choices),
                    goal=random.choice(goal_choices),
                    allergies=allergies,
                    date_birth=date(random.randint(1985, 2005), random.randint(1, 12), random.randint(1, 28)),
                    is_active=True,
                )

                users.append(user)

            print(f"{len(users_data)} active users created.")

            # -----------------------------
            # INGREDIENTS
            # -----------------------------
            ingredient_names = [
                "salt","black pepper","white pepper","garlic","onion","red onion","shallot","spring onion","leek","ginger",
                "turmeric","cumin","coriander","paprika","smoked paprika","oregano","basil","parsley","thyme","rosemary",
                "dill","mint","sage","bay leaves","chives","fennel seeds","caraway seeds","mustard seeds","fenugreek","sumac",
                "cinnamon","nutmeg","cloves","cardamom","star anise","vanilla","saffron","tamarind","curry powder","garam masala",

                "tomato","cherry tomato","potato","sweet potato","carrot","broccoli","cauliflower","spinach","kale","lettuce",
                "iceberg lettuce","arugula","cabbage","red cabbage","bok choy","zucchini","eggplant","bell pepper","red bell pepper","green bell pepper",
                "yellow bell pepper","chili pepper","jalapeno","serrano pepper","habanero","cucumber","pickle","radish","beetroot","turnip",
                "parsnip","celery","celery root","green beans","peas","snow peas","snap peas","corn","baby corn","mushroom",
                "button mushroom","shiitake mushroom","portobello mushroom","enoki mushroom","oyster mushroom","artichoke","asparagus","okra","pumpkin","squash",

                "avocado","apple","green apple","banana","pear","peach","plum","cherry","strawberry","blueberry",
                "raspberry","blackberry","orange","mandarin","grapefruit","lemon","lime","pineapple","mango","papaya",
                "kiwi","pomegranate","coconut","watermelon","melon","fig","date","raisins","cranberries","apricot",

                "chicken breast","chicken thigh","chicken wings","whole chicken","ground chicken","turkey","ground turkey","duck","lamb","ground lamb",
                "beef steak","ground beef","beef brisket","beef ribs","pork chop","pork belly","pork ribs","bacon","ham","sausage",
                "salami","prosciutto","salmon","smoked salmon","tuna","canned tuna","cod","tilapia","mackerel","sardines",
                "anchovies","shrimp","prawns","crab","lobster","scallops","mussels","clams","octopus","squid",

                "egg","egg yolk","egg white","milk","whole milk","skim milk","almond milk","soy milk","oat milk","coconut milk",
                "butter","ghee","margarine","cheddar cheese","mozzarella","parmesan","gouda","brie","camembert","feta",
                "goat cheese","blue cheese","cream cheese","ricotta","mascarpone","yogurt","greek yogurt","heavy cream","sour cream","whipped cream",

                "white rice","brown rice","jasmine rice","basmati rice","wild rice","pasta","spaghetti","penne","fusilli","macaroni",
                "lasagna sheets","noodles","ramen noodles","udon noodles","soba noodles","quinoa","couscous","bulgur","barley","oats",
                "rolled oats","steel cut oats","cornmeal","polenta","flour","all purpose flour","whole wheat flour","bread flour","rice flour","corn flour",

                "sugar","brown sugar","powdered sugar","honey","maple syrup","molasses","agave syrup","chocolate","dark chocolate","milk chocolate",
                "white chocolate","cocoa powder","peanut butter","almond butter","hazelnut spread","jam","strawberry jam","apricot jam","marmalade","caramel",

                "olive oil","extra virgin olive oil","vegetable oil","canola oil","sunflower oil","sesame oil","coconut oil","avocado oil","peanut oil","grapeseed oil",

                "soy sauce","tamari","fish sauce","oyster sauce","hoisin sauce","teriyaki sauce","barbecue sauce","hot sauce","sriracha","ketchup",
                "mustard","dijon mustard","whole grain mustard","mayonnaise","aioli","vinaigrette","balsamic vinegar","apple cider vinegar","rice vinegar","white vinegar",

                "tofu","silken tofu","tempeh","seitan","lentils","red lentils","green lentils","chickpeas","black beans","kidney beans",
                "white beans","pinto beans","navy beans","edamame","split peas",

                "almonds","walnuts","cashews","peanuts","pistachios","hazelnuts","pecans","macadamia nuts","pine nuts","brazil nuts",
                "sunflower seeds","pumpkin seeds","chia seeds","flax seeds","sesame seeds"
            ]
            
            ingredients = []
            for name in ingredient_names[:INGREDIENTS_COUNT]:
                ing, _ = Ingredient.objects.get_or_create(name=name)
                ingredients.append(ing)

            print(f"{len(ingredients)} ingredients created.")

            # -----------------------------
            # CATEGORIES
            # -----------------------------
            category_names = [
                "italian", "mexican", "japanese", "healthy",
                "dessert", "vegan", "quick meals", "mediterranean" 
            ]

            categories = []
            for name in category_names[:CATEGORIES_COUNT]:
                cat, _ = Category.objects.get_or_create(name=name)
                categories.append(cat)

            print(f"{len(categories)} categories created.")

            # -----------------------------
            # RECIPES
            # -----------------------------
            recipes = []

            for i in range(RECIPES_COUNT):
                recipe = Recipe.objects.create(
                    user=random.choice(users),
                    category=random.choice(categories),
                    title=f"Recipe {i}",
                    description=f"Delicious homemade recipe {i}.",
                    meal_type=random.choice(["breakfast", "lunch", "dinner", "snack"]),
                    difficulty=random.choice(["beginner", "intermediate", "advanced"]),
                    cooking_time=random.randint(5, 120),
                    protein=round(random.uniform(5, 50), 1),
                    carbs=round(random.uniform(5, 100), 1),
                    fat=round(random.uniform(5, 50), 1),
                    is_ai_generated=random.choice([True, False]),
                )
                recipes.append(recipe)

                # add random ingredients
                selected = random.sample(ingredients, random.randint(3, MAX_INGREDIENTS_PER_RECIPE))
                for ing in selected:
                    RecipeIngredient.objects.create(
                        recipe=recipe,
                        ingredient=ing,
                        quantity=f"{random.randint(1,10)} unit"
                    )

            print(f"{len(recipes)} recipes created with ingredients.")

            # -----------------------------
            # LIKES
            # -----------------------------
            total_likes = 0
            for recipe in recipes:
                liked_users = random.sample(users, random.randint(0, MAX_LIKES_PER_RECIPE))
                for user in liked_users:
                    recipe_like.objects.get_or_create(user=user, recipe=recipe)
                    total_likes +=1
                recipe.save()

            print(f"{total_likes} likes created.")

            # -----------------------------
            # COMMENTS
            # -----------------------------
            comments_text = [
                "Amazing recipe!",
                "Loved it",
                "Will cook again",
                "Super tasty",
                "Very easy to make",
                "My family liked it",
                "Turned out perfect!",
                "This recipe is a keeper.",
                "So delicious and simple.",
                "Really enjoyed this dish.",
                "Great flavor combination.",
                "Came out better than expected.",
                "Perfect for dinner tonight.",
                "My kids loved it!",
                "Definitely making this again.",
                "Very satisfying meal.",
                "Easy and quick recipe.",
                "Tastes just like a restaurant dish.",
                "The instructions were very clear.",
                "This is now one of my favorites.",
                "So comforting and tasty.",
                "I added a bit more garlic and it was great.",
                "Perfect balance of flavors.",
                "Turned out amazing!",
                "Simple but delicious.",
                "I’ll recommend this to friends.",
                "Very flavorful dish.",
                "Worked great for meal prep.",
                "I followed the recipe exactly and it was perfect.",
                "Loved the texture and taste.",
                "This recipe never disappoints.",
                "Such a great meal idea.",
                "Nice and hearty meal.",
                "So good and filling.",
                "This recipe is fantastic!",
                "Quick and delicious.",
                "Very comforting food.",
                "Loved the spices used here.",
                "Perfect for a busy weeknight.",
                "My whole family enjoyed it.",
                "Really impressed with this recipe.",
                "Came out really tasty.",
                "Great and easy recipe.",
                "I’ll definitely cook this again.",
                "Such a nice flavor.",
                "One of the best recipes I've tried.",
                "Highly recommend this recipe.",
                "This was absolutely delicious.",
                "Very enjoyable meal.",
                "Simple ingredients but great taste.",
                "Fantastic recipe!",
                "So flavorful and satisfying.",
                "I made this for guests and they loved it.",
                "This turned out really well.",
                "Such a great comfort meal.",
                "Loved every bite.",
                "This was super good!",
                "Great for beginners.",
                "Nice and simple recipe.",
                "The flavor was incredible.",
                "Turned out so well.",
                "Very tasty and easy to cook.",
                "This recipe is awesome.",
                "I’ll add this to my regular meals.",
                "Perfect dish for dinner.",
                "I really liked how this turned out."
            ]

            total_comments = 0
            for recipe in recipes:
                for _ in range(random.randint(0, MAX_COMMENTS_PER_RECIPE)):
                    recipe_comment.objects.create(
                        user=random.choice(users),
                        recipe=recipe,
                        content=random.choice(comments_text)
                    )
                    total_comments += 1
                recipe.save()

            print(f"{total_comments} comments created.")

            # -----------------------------
            # RATINGS
            # -----------------------------
            total_ratings = 0
            for recipe in recipes:
                rating_users = random.sample(users, random.randint(0, MAX_RATINGS_PER_RECIPE))
                total_value = 0
                for user in rating_users:
                    value = random.randint(1, 5)
                    recipe_rating.objects.get_or_create(user=user, recipe=recipe, value=value)
                    total_value += value
                    total_ratings += 1
                recipe.save()

            print(f"{total_ratings} ratings created.")




            print("✅ Database seeded successfully!")


