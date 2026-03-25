import json

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.http import require_GET, require_POST

from .models import DemoDataset


def _parse_json(request):
    try:
        return json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return None


def _user_payload(user):
    return {
        'id': user.id,
        'username': user.username,
    }


@require_GET
def csrf_token_view(request):
    return JsonResponse({'csrfToken': get_token(request)})


@require_GET
def session_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({'authenticated': False}, status=401)

    return JsonResponse(
        {
            'authenticated': True,
            'user': _user_payload(request.user),
        }
    )


@require_POST
def register_view(request):
    payload = _parse_json(request)

    if payload is None:
        return JsonResponse({'detail': 'Некорректный JSON.'}, status=400)

    username = str(payload.get('username', '')).strip()
    password = str(payload.get('password', ''))
    password_confirm = str(payload.get('passwordConfirm', ''))

    if not username or not password:
        return JsonResponse(
            {'detail': 'Укажите имя пользователя и пароль.'},
            status=400,
        )

    if password != password_confirm:
        return JsonResponse({'detail': 'Пароли не совпадают.'}, status=400)

    if User.objects.filter(username=username).exists():
        return JsonResponse(
            {'detail': 'Пользователь с таким именем уже существует.'},
            status=400,
        )

    user = User(username=username)

    try:
        validate_password(password, user)
    except ValidationError as exc:
        return JsonResponse({'detail': exc.messages[0]}, status=400)

    user.set_password(password)
    user.save()
    login(request, user)

    return JsonResponse(
        {
            'detail': 'Регистрация выполнена.',
            'user': _user_payload(user),
        },
        status=201,
    )


@require_POST
def login_view(request):
    payload = _parse_json(request)

    if payload is None:
        return JsonResponse({'detail': 'Некорректный JSON.'}, status=400)

    username = str(payload.get('username', '')).strip()
    password = str(payload.get('password', ''))
    user = authenticate(request, username=username, password=password)

    if user is None:
        return JsonResponse({'detail': 'Неверный логин или пароль.'}, status=400)

    login(request, user)

    return JsonResponse(
        {
            'detail': 'Вход выполнен.',
            'user': _user_payload(user),
        }
    )


@require_POST
def logout_view(request):
    logout(request)
    return JsonResponse({'detail': 'Вы вышли из аккаунта.'})


def _require_authenticated_user(request):
    if request.user.is_authenticated:
        return None

    return JsonResponse({'detail': 'Требуется авторизация.'}, status=401)


@require_GET
def demo_dataset_list_view(request):
    auth_error = _require_authenticated_user(request)

    if auth_error:
        return auth_error

    datasets = DemoDataset.objects.all()
    return JsonResponse(
        {
            'results': [
                {
                    'id': dataset.id,
                    'title': dataset.title,
                    'description': dataset.description,
                    'rowCount': len(dataset.data) if isinstance(dataset.data, list) else 0,
                    'updatedAt': dataset.updated_at.isoformat(),
                }
                for dataset in datasets
            ]
        }
    )


@require_GET
def demo_dataset_detail_view(request, dataset_id):
    auth_error = _require_authenticated_user(request)

    if auth_error:
        return auth_error

    try:
        dataset = DemoDataset.objects.get(pk=dataset_id)
    except DemoDataset.DoesNotExist:
        return JsonResponse({'detail': 'Набор данных не найден.'}, status=404)

    return JsonResponse(
        {
            'id': dataset.id,
            'title': dataset.title,
            'description': dataset.description,
            'data': dataset.data if isinstance(dataset.data, list) else [],
        }
    )
