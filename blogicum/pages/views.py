from django.views.generic import TemplateView

from django.shortcuts import render

def custom_403_csrf(request, reason=""):
    return render(request, 'pages/403csrf.html', status=403)

def custom_404(request, exception):
    return render(request, 'pages/404.html', status=404)

def custom_500(request):
    return render(request, 'pages/500.html', status=500)


class AboutView(TemplateView):
    """Страница "О проекте" """
    template_name = 'pages/about.html'

    # Если нужно добавить контекст
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'О проекте'
        return context


class RulesView(TemplateView):
    """Страница "Правила" """
    template_name = 'pages/rules.html'

    # Если нужно добавить контекст
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Правила сайта'
        return context


