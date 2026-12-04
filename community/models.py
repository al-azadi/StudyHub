from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Profile(models.Model):
    THEMES = [('dark','Midnight'),('light','Light'),('ocean','Ocean'),('forest','Forest'),('sunset','Sunset'),('violet','Violet')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    location = models.CharField(max_length=120, blank=True)
    share_location = models.BooleanField(default=False)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_updated = models.DateTimeField(null=True, blank=True)
    theme = models.CharField(max_length=20, choices=THEMES, default='dark')
    website = models.URLField(blank=True)
    def __str__(self): return self.user.username

class Topic(models.Model):
    name = models.CharField(max_length=60, unique=True)
    description = models.CharField(max_length=240, blank=True)
    def __str__(self): return self.name

class Post(models.Model):
    TYPES = [('discussion','Discussion'),('question','Question'),('resource','Learning resource'),('project','Project showcase')]
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=180)
    body = models.TextField()
    post_type = models.CharField(max_length=20, choices=TYPES, default='discussion')
    link = models.URLField(blank=True)
    attachment = models.FileField(upload_to='posts/', blank=True)
    image = models.ImageField(upload_to='post_images/', blank=True)
    created = models.DateTimeField(default=timezone.now)
    updated = models.DateTimeField(auto_now=True)
    class Meta: ordering = ['-created']
    @property
    def score(self): return self.votes.filter(value=1).count() - self.votes.filter(value=-1).count()

class Vote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='votes')
    value = models.SmallIntegerField(choices=[(1,'Up'),(-1,'Down')])
    class Meta: unique_together = ('user','post')

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.TextField()
    created = models.DateTimeField(default=timezone.now)
    class Meta: ordering = ['created']

class Friendship(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_requests')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_requests')
    status = models.CharField(max_length=12, choices=[('pending','Pending'),('accepted','Accepted')], default='pending')
    created = models.DateTimeField(default=timezone.now)
    class Meta: unique_together = ('sender','receiver')

class DirectMessage(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    body = models.TextField()
    created = models.DateTimeField(default=timezone.now)
    read = models.BooleanField(default=False)
    class Meta: ordering = ['created']

class Room(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True)
    host = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hosted_rooms')
    members = models.ManyToManyField(User, related_name='joined_rooms', blank=True)
    created = models.DateTimeField(default=timezone.now)

class RoomMessage(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='messages')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.TextField()
    created = models.DateTimeField(default=timezone.now)

class BotMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bot_messages')
    role = models.CharField(max_length=10, choices=[('user','You'),('assistant','StudyHub AI')])
    content = models.TextField()
    created = models.DateTimeField(default=timezone.now)
