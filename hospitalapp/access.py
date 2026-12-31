from django.shortcuts import redirect


def require_role(request, role):
    if not request.user.is_authenticated or request.user.role != role:
        return redirect('login')
    return None
