"""S8-4: the normal password backend, except that seed_demo's accounts (the demo owner too) can only sign in where demo data is allowed."""

from django.contrib.auth.backends import ModelBackend

from core.demo import demo_allowed, is_demo_account


class DemoAwareModelBackend(ModelBackend):
    def user_can_authenticate(self, user):
        if is_demo_account(user) and not demo_allowed():
            return False
        return super().user_can_authenticate(user)

    def get_user(self, user_id):
        # A demo session made while the switch was on ends as soon as it is turned off.
        user = super().get_user(user_id)
        return None if user is not None and is_demo_account(user) and not demo_allowed() else user


def _allauth_backend():
    from allauth.account.auth_backends import AuthenticationBackend

    return AuthenticationBackend


class DemoAwareAllauthBackend(_allauth_backend()):
    """allauth's email backend with the same rule (it would otherwise sign the demo accounts in by email)."""

    def authenticate(self, request, **credentials):
        user = super().authenticate(request, **credentials)
        return None if user is not None and is_demo_account(user) and not demo_allowed() else user

    def get_user(self, user_id):
        user = super().get_user(user_id)
        return None if user is not None and is_demo_account(user) and not demo_allowed() else user
