"""
HD-4 (Sprint 7, M4): what a server-error report may contain.

With DEBUG off, Django emails ADMINS a report of every 500, and logs it. Django's own filter hides only settings and
POST fields that look like passwords; here every POST value (quiz answers, pregnancy, free text, booking reasons),
every cookie and every local variable of the traceback is blanked. The traceback lines and the request path stay, which
is what fixing the bug needs. With DEBUG on (a developer's machine) nothing is hidden.
"""

from django.views.debug import SafeExceptionReporterFilter


class HealthDataReporterFilter(SafeExceptionReporterFilter):
    def get_post_parameters(self, request):
        if not self.is_active(request) or request is None:
            return super().get_post_parameters(request)
        post = request.POST.copy()
        for key in post:
            post[key] = self.cleansed_substitute
        return post

    def get_safe_cookies(self, request):
        if not self.is_active(request) or request is None:
            return super().get_safe_cookies(request)
        return {key: self.cleansed_substitute for key in request.COOKIES}

    def get_traceback_frame_variables(self, request, tb_frame):
        if not self.is_active(request):
            return super().get_traceback_frame_variables(request, tb_frame)
        return [(name, self.cleansed_substitute) for name in tb_frame.f_locals]
