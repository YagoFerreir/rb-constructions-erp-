from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView


class CustomLoginView(LoginView):
    """
    Class-based view to handle user login.
    Uses the glassmorphic login template.
    """
    template_name = 'core/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    """
    Class-based view to handle user logout.
    """
    next_page = 'login'


class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Class-based view to display the main dashboard.
    Renders context based on user roles (OWNER, ADMIN, OPERACIONAL).
    """
    template_name = 'core/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add role-specific flags to template context
        context['is_owner'] = self.request.user.role == 'OWNER'
        context['is_admin'] = self.request.user.role == 'ADMIN'
        context['is_operacional'] = self.request.user.role == 'OPERACIONAL'
        context['role_display'] = self.request.user.get_role_display()
        return context

