from .models import Topic

def site_context(request):
    return {'topics': Topic.objects.all()[:12]}
