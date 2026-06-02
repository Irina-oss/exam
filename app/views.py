from django.contrib import auth, messages
from django.contrib.auth.hashers import PBKDF2PasswordHasher
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.shortcuts import render, redirect

from app.models import Userapp, Course, Pay, Status, Application


def login(request):
    template = 'app/login.html'
    context = {}

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # аутентификация
        user = auth.authenticate(password=password, username=username)
        if user:
            auth.login(request, user)
            return redirect('main')
    return render(request, template, context)


def registr(request):
    template = 'app/registr.html'
    context = {}
    # noterr = 1
    errors = {}
    if request.method == 'POST':
        lastname = request.POST.get('lastname')
        firstname = request.POST.get('firstname')
        middlename = request.POST.get('middlename')
        phone = request.POST.get('phone')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if not lastname or ' ' in lastname:
            errors['lastname'] = 'Фамилия не может быть пустой или содержать пробелы'
        if not firstname or ' ' in firstname:
            errors['firstname'] = 'Имя не может быть пустой или содержать пробелы'
        if not middlename or ' ' in middlename:
            errors['middlename'] = 'Отчество не может быть пустой или содержать пробелы'
        if not phone or ' ' in phone:
            errors['phone'] = 'Телефон не может быть пустой или содержать пробелы'
        if not email or ' ' in email:
            errors['email'] = 'Почта не может быть пустой или содержать пробелы'
        if not username or ' ' in username:
            errors['username'] = 'Логин не может быть пустой или содержать пробелы'
        elif len(username) < 6:
            errors['username'] = 'Логин не менее 6 символов'
        elif not username.isascii():
            errors['username'] = 'Логин не менее 6 символов'
        if not password or ' ' in password:
            errors['password'] = 'Пароль не может быть пустой или содержать пробелы'
        elif len(password) < 8:
            errors['password'] = 'Пароль не менее 8 символов'

        # if not lastname or ' ' in lastname:
        #     noterr = 0
        # if not firstname or ' ' in firstname:
        #     noterr = 0
        # if ' ' in middlename:
        #     noterr = 0
        # if not phone or ' ' in phone:
        #     noterr = 0
        # if not username or ' ' in username:
        #     noterr = 0
        # if not email or ' ' in email:
        #     noterr = 0
        # if not password or ' ' in password:
        #     noterr = 0
        # try:
        #     user = User.objects.get(username=username)
        # except User.DoesNotExist:
        #     user = None
        # if user:
        #     noterr = 0
        # try:
        #     user = User.objects.get(email=email)
        # except User.DoesNotExist:
        #     user = None
        # if user:
        #     noterr = 0


        if not errors:
            hasher = PBKDF2PasswordHasher()
            hash_password = hasher.encode(password, salt='extra')
            user = User.objects.create(password=hash_password, username=username, first_name=firstname, last_name=lastname, email=email)
            userapp = Userapp.objects.create(middlename=middlename, phone=phone, fk_user=user)

            user = auth.authenticate(password=password, username=username)
            if user:
                auth.login(request, user)
                return redirect('main')
        context['errors'] = errors
        # context['form_data'] = {
        #     'lastname': lastname,
        #     'firstname': firstname,
        #     'middlename': middlename,
        #     'phone': phone,
        #     'username': username,
        #     'email': email,
        # }
    return render(request, template, context)


def logout(request):
    auth.logout(request)
    return redirect('main')

def main(request):
    template = 'app/main.html'
    context = {}

    if request.user.is_authenticated:
        if request.user.is_staff == 1:
            applications = Application.objects.select_related('fk_userapp__fk_user').all()
        else:
            userapp = Userapp.objects.get(fk_user=request.user)
            applications = Application.objects.filter(fk_userapp=userapp)

        curr_number = int(request.GET.get('page', 1))
        count_per_page = 4
        paginator = Paginator(applications, count_per_page)
        curr_page = paginator.get_page(curr_number)
        applications = curr_page.object_list

        statuses = Status.objects.all()
        context['statuses'] = statuses
        context['applications'] = applications
        context['curr_page'] = curr_page
        
        if request.method == 'POST':
            if request.user.is_staff == 1:
                id_application = request.POST.get('id_application')
                id_status = request.POST.get('id_status')
                application = Application.objects.get(pk_application=id_application)
                status = Status.objects.get(pk_status=id_status)
                application.fk_status = status
                application.save()
            else:
                id_application = request.POST.get('id_application')
                comment = request.POST.get('comment')
                application = Application.objects.get(pk_application=id_application)
                application.comment = comment
                application.save()
    return render(request, template, context)

def application(request):
    if request.user.is_staff == 1:
        messages.error(request, 'Администраторы не могут подавать заявки!')
        return redirect('main')
    template = 'app/application.html'
    context = {}

    if request.user.is_authenticated:
        courses = Course.objects.all()
        context['courses'] = courses
        pays = Pay.objects.all()
        context['pays'] = pays
        if request.method == 'POST':
            date_time = request.POST.get('date_time')
            id_course = request.POST.get('id_course')
            course = Course.objects.get(pk_course=id_course)
            id_pay = request.POST.get('id_pay')
            pay = Pay.objects.get(pk_pay=id_pay)
            status = Status.objects.get(pk_status=1)
            fk_userapp = Userapp.objects.get(fk_user=request.user)

            application = Application.objects.create(
                date_time=date_time,
                fk_course=course,
                fk_pay=pay,
                fk_status=status,
                fk_userapp=fk_userapp
            )
    return render(request, template, context)