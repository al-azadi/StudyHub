from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import *
from .forms import *
def feed(request):
 qs=Post.objects.select_related('author','topic').prefetch_related('votes','comments')
 q=request.GET.get('q',''); kind=request.GET.get('type',''); topic=request.GET.get('topic',''); sort=request.GET.get('sort','new')
 if q: qs=qs.filter(Q(title__icontains=q)|Q(body__icontains=q)|Q(topic__name__icontains=q)|Q(author__username__icontains=q))
 if kind: qs=qs.filter(post_type=kind)
 if topic: qs=qs.filter(topic__name__iexact=topic)
 if sort=='top': qs=sorted(qs,key=lambda p:p.score,reverse=True)
 return render(request,'community/feed.html',{'posts':qs,'topics':Topic.objects.all(),'q':q,'kind':kind,'sort':sort})
def signup(request):
 form=SignUpForm(request.POST or None)
 if request.method=='POST' and form.is_valid(): user=form.save(); Profile.objects.create(user=user); login(request,user); return redirect('feed')
 return render(request,'community/form.html',{'form':form,'heading':'Create your account'})
@login_required
def create_post(request):
 form=PostForm(request.POST or None,request.FILES or None)
 if request.method=='POST' and form.is_valid(): p=form.save(commit=False); p.author=request.user; p.save(); messages.success(request,'Your post is live.'); return redirect('feed')
 return render(request,'community/form.html',{'form':form,'heading':'Create a post'})
def post_detail(request,pk):
 post=get_object_or_404(Post,pk=pk); form=CommentForm(request.POST or None)
 if request.method=='POST' and request.user.is_authenticated and form.is_valid(): c=form.save(commit=False); c.post=post;c.author=request.user;c.save();return redirect('post',pk=pk)
 return render(request,'community/post.html',{'post':post,'form':form})
@login_required
@require_POST
def vote(request,pk):
 p=get_object_or_404(Post,pk=pk); value=1 if request.POST.get('value')=='1' else -1; v,created=Vote.objects.get_or_create(user=request.user,post=p,defaults={'value':value})
 if not created: v.value=value;v.save()
 return redirect(request.META.get('HTTP_REFERER','feed'))
@login_required
def profile(request,username):
 person=get_object_or_404(User,username=username); Profile.objects.get_or_create(user=person); relation=Friendship.objects.filter(Q(sender=request.user,receiver=person)|Q(sender=person,receiver=request.user)).first() if request.user.is_authenticated else None
 can_view_location = person == request.user or bool(relation and relation.status == 'accepted')
 return render(request,'community/profile.html',{'person':person,'relation':relation,'posts':person.posts.all(),'can_view_location':can_view_location})
@login_required
def edit_profile(request):
 profile,_=Profile.objects.get_or_create(user=request.user); form=ProfileForm(request.POST or None,request.FILES or None,instance=profile)
 if request.method=='POST' and form.is_valid():
  profile=form.save()
  if not profile.share_location:
   profile.latitude=None; profile.longitude=None; profile.location_updated=None; profile.save(update_fields=['latitude','longitude','location_updated'])
  messages.success(request,'Profile updated.');return redirect('profile',username=request.user.username)
 return render(request,'community/form.html',{'form':form,'heading':'Edit profile'})
@login_required
@require_POST
def friend_request(request,username):
 target=get_object_or_404(User,username=username)
 if target!=request.user:
  f,created=Friendship.objects.get_or_create(sender=request.user,receiver=target,defaults={'status':'pending'})
  if not created and f.status=='pending': f.delete()
 return redirect('profile',username=username)
@login_required
@require_POST
def accept_friend(request,pk):
 f=get_object_or_404(Friendship,pk=pk,receiver=request.user); f.status='accepted';f.save();return redirect('friends')
@login_required
def friends(request):
 incoming=Friendship.objects.filter(receiver=request.user,status='pending'); outgoing=Friendship.objects.filter(sender=request.user,status='pending'); accepted=Friendship.objects.filter(Q(sender=request.user)|Q(receiver=request.user),status='accepted');return render(request,'community/friends.html',locals())
@login_required
def inbox(request):
 people=User.objects.filter(Q(sent_messages__receiver=request.user)|Q(received_messages__sender=request.user)).distinct().exclude(pk=request.user.pk);return render(request,'community/inbox.html',{'people':people})
@login_required
def chat(request,username):
 other=get_object_or_404(User,username=username); msgs=DirectMessage.objects.filter(Q(sender=request.user,receiver=other)|Q(sender=other,receiver=request.user)); form=MessageForm(request.POST or None)
 if request.method=='POST' and form.is_valid(): m=form.save(commit=False);m.sender=request.user;m.receiver=other;m.save();return redirect('chat',username=username)
 DirectMessage.objects.filter(sender=other,receiver=request.user).update(read=True)
 return render(request,'community/chat.html',{'other':other,'messages_list':msgs,'form':form})
def resources(request): return render(request,'community/resources.html',{'posts':Post.objects.filter(post_type='resource')})
def projects(request): return render(request,'community/resources.html',{'posts':Post.objects.filter(post_type='project'),'projects':True})
@login_required
def rooms(request): return render(request,'community/rooms.html',{'rooms':Room.objects.all()})
@login_required
def create_room(request):
 form=RoomForm(request.POST or None)
 if request.method=='POST' and form.is_valid(): r=form.save(commit=False);r.host=request.user;r.save();r.members.add(request.user);return redirect('room',pk=r.pk)
 return render(request,'community/form.html',{'form':form,'heading':'Create a study room'})
@login_required
def room(request,pk):
 r=get_object_or_404(Room,pk=pk); form=CommentForm(request.POST or None)
 if request.method=='POST' and form.is_valid(): RoomMessage.objects.create(room=r,user=request.user,body=form.cleaned_data['body']);r.members.add(request.user);return redirect('room',pk=pk)
 return render(request,'community/room.html',{'room':r,'messages_list':r.messages.select_related('user'),'form':form})
@login_required
def bot(request):
 history=BotMessage.objects.filter(user=request.user)
 if request.method=='POST':
  prompt=request.POST.get('message','').strip()
  if prompt:
   BotMessage.objects.create(user=request.user,role='user',content=prompt)
   # Local fallback is deliberately transparent; configure an AI provider to enable generative answers.
   answer='I can help you break this into steps. First, define the learning goal, list what you already know, then work through one small example. For a more tailored answer, tell me your subject, level, and deadline. (Local StudyHub helper — connect an AI API for generated responses.)'
   BotMessage.objects.create(user=request.user,role='assistant',content=answer)
  return redirect('bot')
 return render(request,'community/bot.html',{'history':history})

@login_required
@require_POST
def update_live_location(request):
    """Accept browser GPS only after the member explicitly enables sharing."""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if not profile.share_location:
        return JsonResponse({'ok': False, 'error': 'Enable location sharing in profile settings first.'}, status=403)
    try:
        lat = float(request.POST.get('latitude', ''))
        lon = float(request.POST.get('longitude', ''))
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError
    except (TypeError, ValueError):
        return JsonResponse({'ok': False, 'error': 'Invalid GPS coordinates.'}, status=400)
    profile.latitude = lat
    profile.longitude = lon
    profile.location_updated = timezone.now()
    profile.save(update_fields=['latitude', 'longitude', 'location_updated'])
    return JsonResponse({'ok': True, 'updated': profile.location_updated.isoformat()})
