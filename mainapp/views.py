from django.shortcuts import render,redirect
from .models import LoginInfo, JobSeeker, Enquiry
from django.contrib import messages
from django.contrib.auth.hashers import check_password
from adminapp.models import JobInfo
import datetime

# Create your views here.
def index(request):
    return render(request,'index.html')

def about(request):
    return render(request,'about.html')

def contact(request):
    if request.method == "POST":
        name = request.POST.get("name")
        contactno = request.POST.get("contactno")
        emailaddress = request.POST.get("emailaddress")
        enquirytext = request.POST.get("enquirytext")
        posteddate = datetime.date.today().strftime("%d/%m/%Y")
        enq = Enquiry(name=name, contactno=contactno, emailaddress=emailaddress, enquirytext=enquirytext, posteddate=posteddate)
        enq.save()
        messages.success(request,"Message Sent Successfully")
        return redirect('contact')
    return render(request,'contact.html')

def faq(request):
    return render(request,'faq.html')

def jobs(request):
    ji = JobInfo.objects.all().order_by('-id')
    return render(request,'jobs.html',{"ji":ji})

def login(request):
    if request.method=="POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        try:
            user = LoginInfo.objects.get(username=username)
            stored = user.password
            if stored.startswith('pbkdf2_sha256$'):
                valid = check_password(password, stored)
            else:
                valid = stored == password
            if not valid:
                raise LoginInfo.DoesNotExist
            if user is not None:
                if user.usertype == 'admin':
                    messages.success(request, "welcome Admin")
                    request.session['adminid'] =user.username
                    return redirect("admindash")
                elif user.usertype == 'jobseeker':
                    #messages.success(request, "Welcome job seeker")
                    request.session['userid']=user.username
                    return redirect("userdash")
        except LoginInfo.DoesNotExist:
            messages.error(request, "Invalid username or password")
            return redirect("login")
    return render(request,'login.html')

def register(request):
    if request.method=="POST":
        name = request.POST.get("name")
        gender = request.POST.get("gender")
        contactno = request.POST.get("contactno")
        emailaddress = request.POST.get("emailaddress")
        qualification = request.POST.get("qualification")
        experience = request.POST.get("experience")
        keyskill = request.POST.get("keyskill")
        address = request.POST.get("address")
        password = request.POST.get("password")
        if LoginInfo.objects.filter(username=emailaddress).exists() or JobSeeker.objects.filter(emailaddress=emailaddress).exists():
            messages.error(request, "An account with this email already exists")
            return redirect("register")
        js = JobSeeker(name=name,gender=gender,contactno=contactno,emailaddress=emailaddress,qualification=qualification,experience=experience,keyskill=keyskill,address=address,)
        li = LoginInfo(usertype = 'jobseeker', username = emailaddress, password = password)
        js.save()
        li.save()
        messages.success(request, "Registration done")
        return redirect("register")
        
    return render(request,'register.html')

