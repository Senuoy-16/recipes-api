from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminOrReadOnlyDelete(BasePermission):
    """
    - Anyone can read (GET, HEAD, OPTIONS)
    - Only admin can DELETE
    - Authenticated users can POST/PUT/PATCH
    """

    def has_permission(self, request, view):
        
        #('GET', 'HEAD', 'OPTIONS')
        if request.method in SAFE_METHODS: 
            return True

        if request.method == "DELETE":
            return request.user and request.user.is_staff

        return request.user and request.user.is_authenticated