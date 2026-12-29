# from typing import List, Optional
# from uuid import UUID
# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlmodel import Session, select

# from app.crud import user as crud_user
# from app.core.database import get_db
# from app.api.v1.deps import get_current_user
# from app.models.profile import Profile
# from app.models.status_catalog import UserStatus
# from app.models.user import User
# from app.schemas.user import (
#     TokenResponse,
#     UserCreate,
#     UserLogin,
#     UserRead,
#     UserStatusUpdate,
#     ProfileRead,
#     UserProfileUpdate,
# )
# from app.core.security import create_access_token, verify_password
# from app.core.roles import ROLE_NAMES

# # Prefix /users để khớp với Frontend gọi /api/v1/users/...
# router = APIRouter(prefix="/users", tags=["users"])


# def to_read(user: User, session: Optional[Session] = None) -> UserRead:
#     profile_obj = getattr(user, "profile", None)
#     if profile_obj is None and session is not None:
#         profile_obj = session.exec(
#             select(Profile).where(Profile.user_id == user.user_id)
#         ).first()

#     profile_read = ProfileRead.model_validate(profile_obj) if profile_obj else None

#     return UserRead(
#         user_id=user.user_id,
#         username=user.username,
#         email=user.email,
#         role_id=user.role_id,
#         role=ROLE_NAMES.get(user.role_id, "STUDENT"),
#         status_id=user.status_id,
#         birthdate=user.birthdate,
#         created_at=user.created_at,
#         profile=profile_read,
#     )


# # 1. API CẤP TÀI KHOẢN GIẢNG VIÊN / INSTRUCTOR -> POST /api/v1/users/instructor
# @router.post("/instructor", response_model=UserRead, status_code=status.HTTP_201_CREATED)
# def create_instructor(data: UserCreate, session: Session = Depends(get_db)):
#     if crud_user.get_by_email(session, data.email):
#         raise HTTPException(status.HTTP_409_CONFLICT, detail="Email đã được sử dụng")
#     if crud_user.get_by_username(session, data.username):
#         raise HTTPException(status.HTTP_409_CONFLICT, detail="Username đã được sử dụng")

#     new_user = crud_user.create_user(session, data)
#     return to_read(new_user, session)


# # 2. API LẤY DANH SÁCH TOÀN BỘ NGƯỜI DÙNG -> GET /api/v1/users
# # @router.get("", response_model=List[UserRead])
# # def list_all_users(session: Session = Depends(get_db)):
# #     users = crud_user.get_all_users(session)
# #     return [to_read(u, session) for u in users]


# # 3. API ĐỔI TRẠNG THÁI NGƯỜI DÙNG -> PATCH /api/v1/users/{user_id}/status
# @router.patch("/{user_id}/status", response_model=UserRead)
# def update_status(user_id: UUID, data: UserStatusUpdate, session: Session = Depends(get_db)):
#     updated_user = crud_user.update_user_status(session, user_id, data.status_id)
#     if not updated_user:
#         raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Không tìm thấy người dùng")
#     return to_read(updated_user, session)


# # 4. API ĐĂNG NHẬP / LOGIN -> POST /api/v1/users/login
# @router.post("/login", response_model=TokenResponse)
# def login(data: UserLogin, session: Session = Depends(get_db)):
#     user = crud_user.get_by_email(session, data.email)
#     if not user or not user.password or not verify_password(data.password, user.password):
#         raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Sai email hoặc mật khẩu")
#     if user.status_id != UserStatus.ACTIVE.value:
#         raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Tài khoản đã bị khóa")

#     token = create_access_token(str(user.user_id), ROLE_NAMES.get(user.role_id, "STUDENT"))
#     return TokenResponse(access_token=token, user=to_read(user, session))


# # 5. API LẤY THÔNG TIN CÁ NHÂN -> GET /api/v1/users/me
# @router.get("/me", response_model=UserRead)
# def me(
#     user: User = Depends(get_current_user),
#     session: Session = Depends(get_db),
# ):
#     return to_read(user, session)


# # 6. API ĐĂNG KÝ CÔNG KHẢI -> POST /api/v1/users/register
# @router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
# def register(data: UserCreate, session: Session = Depends(get_db)):
#     if crud_user.get_by_email(session, data.email):
#         raise HTTPException(status.HTTP_409_CONFLICT, detail="Email đã được sử dụng")
#     if crud_user.get_by_username(session, data.username):
#         raise HTTPException(status.HTTP_409_CONFLICT, detail="Username đã được sử dụng")

#     new_user = crud_user.create_user(session, data)
#     return to_read(new_user, session)


# # 7. API CẬP NHẬT HỒ SƠ CÁ NHÂN -> PATCH /api/v1/users/me
# @router.patch("/me", response_model=UserRead)
# def update_me(
#     data: UserProfileUpdate,
#     user: User = Depends(get_current_user),
#     session: Session = Depends(get_db),
# ):
#     updated_user = crud_user.update_user_profile(session, user, data)
#     return to_read(updated_user, session)





# import math
# from fastapi import APIRouter, Depends, HTTPException, Query, status
# from app.schemas.user import PaginatedUserResponse

# # 2. API LẤY DANH SÁCH NGƯỜI DÙNG CÓ PHÂN TRANG -> GET /api/v1/users
# @router.get("", response_model=PaginatedUserResponse)
# def list_all_users(
#     page: int = Query(1, ge=1, description="Trang hiện tại"),
#     page_size: int = Query(20, ge=1, le=100, description="Số dòng mỗi trang"),
#     search: Optional[str] = Query(None, description="Tìm username, email, họ tên"),
#     role: Optional[str] = Query(None, description="ADMIN | INSTRUCTOR | STUDENT"),
#     status: Optional[str] = Query(None, description="ACTIVE | BANNED"),
#     session: Session = Depends(get_db),
# ):
#     rows, total = crud_user.get_users_paginated(
#         session=session,
#         page=page,
#         page_size=page_size,
#         search=search,
#         role=role,
#         status=status,
#     )

#     items = [
#         UserRead(
#             user_id=u.user_id,
#             username=u.username,
#             email=u.email,
#             role_id=u.role_id,
#             role=ROLE_NAMES.get(u.role_id, "STUDENT"),
#             status_id=u.status_id,
#             birthdate=u.birthdate,
#             created_at=u.created_at,
#             profile=ProfileRead.model_validate(p) if p else None,
#         )
#         for u, p in rows
#     ]

#     total_pages = math.ceil(total / page_size) if total > 0 else 1

#     return PaginatedUserResponse(
#         items=items,
#         total=total,
#         page=page,
#         page_size=page_size,
#         total_pages=total_pages,
#     )


# _____code mới____



import math
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from app.crud import user as crud_user
from app.core.database import get_db
from app.api.v1.deps import get_current_user
from app.models.profile import Profile
from app.models.status_catalog import UserStatus
from app.models.user import User
from app.schemas.user import (
    TokenResponse,
    UserCreate,
    UserLogin,
    UserRead,
    UserStatusUpdate,
    ProfileRead,
    UserProfileUpdate,
    PaginatedUserResponse,
)
from app.core.security import create_access_token, verify_password
from app.core.roles import ROLE_NAMES

# Prefix /users để khớp với Frontend gọi /api/v1/users/...
router = APIRouter(prefix="/users", tags=["users"])

STUDENT_ROLE_ID = 2
INSTRUCTOR_ROLE_ID = 3


def require_admin(user: User = Depends(get_current_user)) -> User:
    role_name = str(ROLE_NAMES.get(user.role_id, "STUDENT")).upper()
    if role_name != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chỉ quản trị viên (ADMIN) mới có quyền thực hiện thao tác này!",
        )
    return user


def to_read(user: User, session: Optional[Session] = None) -> UserRead:
    profile_obj = getattr(user, "profile", None)
    if profile_obj is None and session is not None:
        profile_obj = session.exec(
            select(Profile).where(Profile.user_id == user.user_id)
        ).first()

    profile_read = ProfileRead.model_validate(profile_obj) if profile_obj else None

    return UserRead(
        user_id=user.user_id,
        username=user.username,
        email=user.email,
        role_id=user.role_id,
        role=ROLE_NAMES.get(user.role_id, "STUDENT"),
        status_id=user.status_id,
        birthdate=user.birthdate,
        created_at=user.created_at,
        profile=profile_read,
    )


# 1. API CẤP TÀI KHOẢN GIẢNG VIÊN (CHỈ ADMIN) -> POST /api/v1/users/instructor
@router.post("/instructor", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_instructor(
    data: UserCreate,
    session: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    if crud_user.get_by_email(session, data.email):
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Email đã được sử dụng")
    if crud_user.get_by_username(session, data.username):
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Username đã được sử dụng")

    safe_data = data.model_copy(
        update={
            "role_id": INSTRUCTOR_ROLE_ID,
            "status_id": UserStatus.ACTIVE.value,
        }
    )
    new_user = crud_user.create_user(session, safe_data)
    return to_read(new_user, session)


# 2. API LẤY DANH SÁCH NGƯỜI DÙNG CÓ PHÂN TRANG (CHỈ ADMIN) -> GET /api/v1/users
@router.get("", response_model=PaginatedUserResponse)
def list_all_users(
    page: int = Query(1, ge=1, description="Trang hiện tại"),
    page_size: int = Query(20, ge=1, le=100, description="Số dòng mỗi trang"),
    search: Optional[str] = Query(None, description="Tìm username, email, họ tên"),
    role: Optional[str] = Query(None, description="ADMIN | INSTRUCTOR | STUDENT"),
    status: Optional[str] = Query(None, description="ACTIVE | BANNED"),
    session: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    rows, total = crud_user.get_users_paginated(
        session=session,
        page=page,
        page_size=page_size,
        search=search,
        role=role,
        status=status,
    )

    items = [
        UserRead(
            user_id=u.user_id,
            username=u.username,
            email=u.email,
            role_id=u.role_id,
            role=ROLE_NAMES.get(u.role_id, "STUDENT"),
            status_id=u.status_id,
            birthdate=u.birthdate,
            created_at=u.created_at,
            profile=ProfileRead.model_validate(p) if p else None,
        )
        for u, p in rows
    ]

    total_pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedUserResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


# 3. API ĐỔI TRẠNG THÁI NGƯỜI DÙNG (CHỈ ADMIN) -> PATCH /api/v1/users/{user_id}/status
@router.patch("/{user_id}/status", response_model=UserRead)
def update_status(
    user_id: UUID,
    data: UserStatusUpdate,
    session: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    updated_user = crud_user.update_user_status(session, user_id, data.status_id)
    if not updated_user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Không tìm thấy người dùng")
    return to_read(updated_user, session)


# 4. API ĐĂNG NHẬP / LOGIN -> POST /api/v1/users/login
@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, session: Session = Depends(get_db)):
    user = crud_user.get_by_email(session, data.email)
    if not user or not user.password or not verify_password(data.password, user.password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Sai email hoặc mật khẩu")
    if user.status_id != UserStatus.ACTIVE.value:
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Tài khoản đã bị khóa")

    token = create_access_token(str(user.user_id), ROLE_NAMES.get(user.role_id, "STUDENT"))
    return TokenResponse(access_token=token, user=to_read(user, session))


# 5. API LẤY THÔNG TIN CÁ NHÂN -> GET /api/v1/users/me
@router.get("/me", response_model=UserRead)
def me(
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    return to_read(user, session)


# 6. API ĐĂNG KÝ CÔNG KHAI (ÉP CỨNG STUDENT) -> POST /api/v1/users/register
@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, session: Session = Depends(get_db)):
    if crud_user.get_by_email(session, data.email):
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Email đã được sử dụng")
    if crud_user.get_by_username(session, data.username):
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Username đã được sử dụng")

    safe_data = data.model_copy(
        update={
            "role_id": STUDENT_ROLE_ID,
            "status_id": UserStatus.ACTIVE.value,
        }
    )
    new_user = crud_user.create_user(session, safe_data)
    return to_read(new_user, session)


# 7. API CẬP NHẬT HỒ SƠ CÁ NHÂN -> PATCH /api/v1/users/me
@router.patch("/me", response_model=UserRead)
def update_me(
    data: UserProfileUpdate,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    updated_user = crud_user.update_user_profile(session, user, data)
    return to_read(updated_user, session)




from app.core.email import send_otp_email
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from app.models.password_reset import PasswordReset
from app.schemas.user import (
    ForgotPasswordRequest,
    VerifyOtpRequest,
    VerifyOtpResponse,
    ResetPasswordRequest,
)
from app.core.security import hash_password  # Kiểm tra lại tên hàm hash mật khẩu trong security.py của bạn


def _hash_value(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


# 8. API QUÊN MẬT KHẨU (GỬI OTP) -> POST /api/v1/users/forgot-password
@router.post("/forgot-password")
def forgot_password(data: ForgotPasswordRequest, session: Session = Depends(get_db)):
    user = crud_user.get_by_email(session, data.email)

    # Bảo mật: Trả về câu chung chung để không lộ email nào đã đăng ký
    if not user:
        return {"message": "Nếu email tồn tại, mã OTP đã được gửi."}

    # Vô hiệu hóa các mã OTP cũ chưa dùng của user này
    old_records = session.exec(
        select(PasswordReset).where(
            PasswordReset.user_id == user.user_id,
            PasswordReset.is_used == False,
        )
    ).all()
    for rec in old_records:
        rec.is_used = True
        session.add(rec)

    # Tạo OTP 6 số ngẫu nhiên (sống 10 phút)
    otp = f"{secrets.randbelow(1_000_000):06d}"
    reset_record = PasswordReset(
        user_id=user.user_id,
        otp_hash=_hash_value(otp),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
        is_used=False,
        attempts=0,
    )
    session.add(reset_record)
    session.commit()

    # TODO: Thay dòng print này bằng hàm gửi Email thật (smtplib / RabbitMQ)
    send_otp_email(user.email, otp)

    return {"message": "Nếu email tồn tại, mã OTP đã được gửi."}


# 9. API XÁC THỰC OTP -> POST /api/v1/users/verify-otp
@router.post("/verify-otp", response_model=VerifyOtpResponse)
def verify_otp(data: VerifyOtpRequest, session: Session = Depends(get_db)):
    user = crud_user.get_by_email(session, data.email)
    if not user:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Mã OTP không đúng hoặc đã hết hạn")

    record = session.exec(
        select(PasswordReset)
        .where(
            PasswordReset.user_id == user.user_id,
            PasswordReset.is_used == False,
            PasswordReset.otp_hash.is_not(None),
        )
        .order_by(PasswordReset.created_at.desc())
    ).first()

    now = datetime.now(timezone.utc)
    if not record:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Mã OTP không tồn tại hoặc đã được sử dụng")

    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at < now:
        record.is_used = True
        session.add(record)
        session.commit()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Mã OTP đã hết hạn")

    if record.attempts >= 5:
        record.is_used = True
        session.add(record)
        session.commit()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Bạn đã nhập sai quá 5 lần, vui lòng gửi lại mã mới")

    if record.otp_hash != _hash_value(data.otp):
        record.attempts += 1
        session.add(record)
        session.commit()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Mã OTP không chính xác")

    # Đúng OTP -> Xóa OTP, tạo reset_token (sống 5 phút) để bước 3 dùng
    reset_token = secrets.token_urlsafe(32)
    record.otp_hash = None
    record.reset_token_hash = _hash_value(reset_token)
    record.expires_at = now + timedelta(minutes=5)
    session.add(record)
    session.commit()

    return VerifyOtpResponse(reset_token=reset_token)


# 10. API ĐẶT LẠI MẬT KHẨU -> POST /api/v1/users/reset-password
@router.post("/reset-password")
def reset_password(data: ResetPasswordRequest, session: Session = Depends(get_db)):
    if data.new_password != data.confirm_password:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Mật khẩu xác nhận không khớp")

    token_hash = _hash_value(data.reset_token)
    record = session.exec(
        select(PasswordReset).where(
            PasswordReset.reset_token_hash == token_hash,
            PasswordReset.is_used == False,
        )
    ).first()

    now = datetime.now(timezone.utc)
    if not record:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Phiên đặt lại mật khẩu không hợp lệ hoặc đã được sử dụng")

    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at < now:
        record.is_used = True
        session.add(record)
        session.commit()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Phiên đặt lại mật khẩu đã hết hạn, vui lòng thử lại")

    user = session.get(User, record.user_id)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Không tìm thấy người dùng")

    # Cập nhật mật khẩu mới (đã hash) & đánh dấu token đã dùng
    user.password = hash_password(data.new_password)
    record.is_used = True
    record.reset_token_hash = None

    session.add(user)
    session.add(record)
    session.commit()

    return {"message": "Đổi mật khẩu thành công! Vui lòng đăng nhập lại."}