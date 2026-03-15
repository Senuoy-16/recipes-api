from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class RegisterThrottle(AnonRateThrottle):
    scope = "register"


class LoginThrottle(AnonRateThrottle):
    scope = "login"


class ActivationThrottle(AnonRateThrottle):
    scope = "activation"


class ResendActivationThrottle(AnonRateThrottle):
    scope = "resend_activation"


class TokenRefreshThrottle(UserRateThrottle):
    scope = "token_refresh"


class LogoutThrottle(UserRateThrottle):
    scope = "logout"



class UserProfileThrottle(UserRateThrottle):
    scope = "user_profile"


class UserUpdateThrottle(UserRateThrottle):
    scope = "user_update"


class UserDeleteThrottle(UserRateThrottle):
    scope = "user_delete"