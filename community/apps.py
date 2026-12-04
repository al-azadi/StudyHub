
from django.apps import AppConfig
from django.db.models.signals import post_migrate


class CommunityConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'community'

    def ready(self):
        post_migrate.connect(
            create_default_topics,
            sender=self,
            dispatch_uid='community.create_default_topics'
        )


def create_default_topics(sender, **kwargs):
    from django.db import connections
    from django.db.utils import OperationalError, ProgrammingError
    from .models import Topic

    database = kwargs.get('using', 'default')
    connection = connections[database]

    # Do not try to create topics until their table exists.
    if not connection.introspection.table_names().__contains__(
        Topic._meta.db_table
    ):
        return

    topics = [
        ('Mathematics', 'Mathematics and problem solving'),
        ('Science', 'Science and discoveries'),
        ('Technology', 'Programming and technology'),
        ('Business', 'Business and entrepreneurship'),
        ('Languages', 'Languages and communication'),
        ('Arts', 'Arts and creativity'),
        ('General', 'General learning discussions'),
        ('Projects', 'Share your projects'),
        ('Study Tips', 'Study methods and productivity'),
    ]

    for name, description in topics:
        try:
            Topic.objects.using(database).get_or_create(
                name=name,
                defaults={'description': description}
            )
        except (OperationalError, ProgrammingError):
            # A missing table should not break unrelated migrations.
            continue
