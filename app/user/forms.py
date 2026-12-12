from django import forms
from django.contrib.auth import authenticate, password_validation
from django.core.validators import RegexValidator

from core.demo import DEMO_EMAIL_DOMAIN, demo_allowed

from .marketing import MARKETING_HELP, MARKETING_LABEL
from .models import User
from django.utils.translation import gettext_lazy as _


# Django review M1 (Sprint 8): a phone number is digits, with an optional leading + and spaces or hyphens between.
PHONE_VALIDATOR = RegexValidator(r"^\+?\d[\d -]{5,13}\d$", _("Enter a phone number, for example 01712345678."))


def refuse_demo_email(form, email):
    """Django review M6: demo accounts can't sign in where demo is off, so their domain isn't offered there."""
    if email and email.lower().endswith(DEMO_EMAIL_DOMAIN) and not demo_allowed():
        form.add_error("email", _("Please use a different email address."))


class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(label=_("Confirm Password"), widget=forms.PasswordInput)
    # DF-4 (N-7): its own box, never ticked, never required; the view stores it (it is not in Meta.fields).
    marketing_opt_in = forms.BooleanField(label=MARKETING_LABEL, help_text=MARKETING_HELP, required=False,
                                          widget=forms.CheckboxInput(attrs={"aria-describedby": "marketing-help"}))

    class Meta:
        model = User
        fields = ["first_name", "last_name", "username", "email", "phone_number"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone_number"].required = True     # GR-4: optional on the model only for Google accounts

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        refuse_demo_email(self, cleaned_data.get("email"))
        if password and password_confirm:
            if password != password_confirm:
                raise forms.ValidationError(_("Passwords do not match."))
        if password:
            # HD-4 (Sprint 7, M1): the project's AUTH_PASSWORD_VALIDATORS were never applied here; "1" was accepted.
            candidate = self.instance
            for field in ("username", "email", "first_name", "last_name"):
                setattr(candidate, field, cleaned_data.get(field) or getattr(candidate, field, ""))
            try:
                password_validation.validate_password(password, candidate)
            except forms.ValidationError as error:
                self.add_error("password", error)

        return cleaned_data

    def validate_unique(self):
        """
        S8-3 (owner decision 2): no registration enumeration. A taken email or phone number is not reported as an
        error; the view answers the same as for a new account (see register). The username stays a checked public handle.
        """
        exclude = set(self._get_validation_exclusions()) | {"email", "phone_number"}
        try:
            self.instance.validate_unique(exclude=exclude)
        except forms.ValidationError as error:
            self._update_errors(error)
        email = self.cleaned_data.get("email")
        phone = self.cleaned_data.get("phone_number")
        self.email_taken = bool(email) and User.objects.filter(email__iexact=email).exists()
        self.phone_taken = bool(phone) and User.objects.filter(phone_number=phone).exists()

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password")
        user.set_password(password)
        if commit:
            user.save()
        return user


class UserLoginForm(forms.Form):
    email = forms.EmailField(label=_("Email"), widget=forms.EmailInput(attrs={"class": "form-control"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))

    def clean(self):
        email = self.cleaned_data.get("email")
        password = self.cleaned_data.get("password")

        if email and password:
            self.user = authenticate(username=email, password=password)
            if self.user is None:
                raise forms.ValidationError(_("Invalid email or password."))
            if not self.user.is_active:
                raise forms.ValidationError(_("This account is inactive."))

        return self.cleaned_data

    def get_user(self):
        return self.user if hasattr(self, "user") else None


class BookingAccountForm(forms.Form):
    """S8-2: the shortest sign-up, inside the booking form (name, email, phone, password). No email verification."""

    name = forms.CharField(label=_("Your name"), max_length=100, widget=forms.TextInput(attrs={"autocomplete": "name"}))
    email = forms.EmailField(label=_("Email"), max_length=100, widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    phone_number = forms.CharField(label=_("Phone (for the doctor to reach you)"), max_length=15, validators=[PHONE_VALIDATOR],
                                   widget=forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}))
    password = forms.CharField(label=_("Choose a password"), widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
                               help_text=_("If you already have an account, use its email and password."))

    def clean(self):
        cleaned = super().clean()
        password, email = cleaned.get("password"), cleaned.get("email")
        refuse_demo_email(self, email)
        # The project's password rules, always (checking them only for new emails would tell which emails exist).
        if password and email:
            first, _sep, last = (cleaned.get("name") or "").partition(" ")
            try:
                password_validation.validate_password(password, User(email=email, first_name=first, last_name=last))
            except forms.ValidationError as error:
                self.add_error("password", error)
        return cleaned


class MarketingOptInForm(forms.Form):
    """DF-4 (N-7): the one marketing box at booking and in account settings (prefix "marketing"). Never ticked, never required."""

    opt_in = forms.BooleanField(label=MARKETING_LABEL, help_text=MARKETING_HELP, required=False,
                                widget=forms.CheckboxInput(attrs={"aria-describedby": "marketing-help"}))
