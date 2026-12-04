from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile,Post,Comment,Room,DirectMessage
class SignUpForm(UserCreationForm):
 email=forms.EmailField(required=True)
 class Meta: model=User; fields=('username','email','password1','password2')
class ProfileForm(forms.ModelForm):
 class Meta: model=Profile; fields=('bio','avatar','location','share_location','theme','website')
class PostForm(forms.ModelForm):
 class Meta: model=Post; fields=('title','body','post_type','topic','link','image','attachment'); widgets={'body':forms.Textarea(attrs={'rows':5})}
class CommentForm(forms.ModelForm):
 class Meta: model=Comment; fields=('body',); widgets={'body':forms.TextInput(attrs={'placeholder':'Add to the discussion…'})}
class RoomForm(forms.ModelForm):
 class Meta: model=Room; fields=('name','description','topic')
class MessageForm(forms.ModelForm):
 class Meta: model=DirectMessage; fields=('body',); widgets={'body':forms.TextInput(attrs={'placeholder':'Write a message…'})}
