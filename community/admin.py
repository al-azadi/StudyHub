from django.contrib import admin
from .models import *
admin.site.register([Profile,Topic,Post,Vote,Comment,Friendship,DirectMessage,Room,RoomMessage,BotMessage])
