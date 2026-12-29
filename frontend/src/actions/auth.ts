// 'use server';

// import { api, getAuthApiUrl } from "@/src/lib/api";
// import { type SessionUser } from "@/src/lib/session";
// import { cookies } from "next/headers";

// export interface RegisterData {
//   username: string;
//   email: string;
//   password: string;
//   first_name?: string;
//   last_name?: string;
// }

// export interface TokenResponse {
//   access_token: string;
//   user: SessionUser;
// }

// async function setAuthCookies(data: TokenResponse) {
//   const cookieStore = await cookies();
//   const cookieConfig = {
//     secure: process.env.NODE_ENV === "production",
//     sameSite: "lax" as const,
//     maxAge: 60 * 60 * 24 * 365, // 1 năm
//     path: "/",
//     httpOnly: false, // Để Client JS có thể đọc đồng bộ
//   };

//   if (data.access_token) {
//     cookieStore.set("token", data.access_token, cookieConfig);
//   }

//   if (data.user) {
//     cookieStore.set("user_info", JSON.stringify(data.user), cookieConfig);
//     const roleToStore = data.user.role ? data.user.role.toLowerCase().trim() : "";
//     cookieStore.set("user_role", roleToStore, cookieConfig);
//   }
// }

// export async function register(data: RegisterData) {
//   try {
//     const authUrl = getAuthApiUrl();
//     const res = await api<SessionUser>(authUrl, "/users/register", {
//       method: "POST",
//       body: JSON.stringify(data),
//       isPublic: true,
//     });
//     return { success: true, data: res };
//   } catch (err: any) {
//     const msg = err instanceof Error ? err.message : "Đăng ký thất bại!";
//     return { success: false, error: msg };
//   }
// }

// export async function login(email: string, password: string) {
//   try {
//     const authUrl = getAuthApiUrl();
//     const res = await api<TokenResponse>(authUrl, "/users/login", {
//       method: "POST",
//       body: JSON.stringify({ email, password }),
//       isPublic: true,
//     });

//     await setAuthCookies(res);
//     return { success: true, data: res };
//   } catch (err: any) {
//     const msg = err instanceof Error ? err.message : "Nhập sai mật khẩu hoặc email!";
//     return { success: false, error: msg };
//   }
// }

// export async function logout() {
//   const cookieStore = await cookies();
//   cookieStore.delete("token");
//   cookieStore.delete("user_info");
//   cookieStore.delete("user_role");
// }







// code mới


'use server';

import { api, getAuthApiUrl } from "@/src/lib/api";
import { type SessionUser } from "@/src/lib/session";
import { cookies } from "next/headers";

export interface RegisterData {
  username: string;
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
}

export interface TokenResponse {
  access_token: string;
  user: SessionUser;
}

export interface VerifyOtpResponse {
  reset_token: string;
  message?: string;
}

async function setAuthCookies(data: TokenResponse) {
  const cookieStore = await cookies();
  const cookieConfig = {
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax" as const,
    maxAge: 60 * 60 * 24 * 365, // 1 năm
    path: "/",
    httpOnly: false, // Để Client JS có thể đọc đồng bộ
  };

  if (data.access_token) {
    cookieStore.set("token", data.access_token, cookieConfig);
  }

  if (data.user) {
    cookieStore.set("user_info", JSON.stringify(data.user), cookieConfig);
    const roleToStore = data.user.role ? data.user.role.toLowerCase().trim() : "";
    cookieStore.set("user_role", roleToStore, cookieConfig);
  }
}

export async function register(data: RegisterData) {
  try {
    const authUrl = getAuthApiUrl();
    const res = await api<SessionUser>(authUrl, "/users/register", {
      method: "POST",
      body: JSON.stringify(data),
      isPublic: true,
    });
    return { success: true, data: res };
  } catch (err: any) {
    const msg = err instanceof Error ? err.message : "Đăng ký thất bại!";
    return { success: false, error: msg };
  }
}

export async function login(email: string, password: string) {
  try {
    const authUrl = getAuthApiUrl();
    const res = await api<TokenResponse>(authUrl, "/users/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
      isPublic: true,
    });

    await setAuthCookies(res);
    return { success: true, data: res };
  } catch (err: any) {
    const msg = err instanceof Error ? err.message : "Nhập sai mật khẩu hoặc email!";
    return { success: false, error: msg };
  }
}

export async function logout() {
  const cookieStore = await cookies();
  cookieStore.delete("token");
  cookieStore.delete("user_info");
  cookieStore.delete("user_role");
}

// --- LUỒNG QUÊN MẬT KHẨU (3 BƯỚC) ---

export async function forgotPassword(email: string) {
  try {
    const authUrl = getAuthApiUrl();
    const res = await api<{ message?: string }>(authUrl, "/users/forgot-password", {
      method: "POST",
      body: JSON.stringify({ email }),
      isPublic: true,
    });
    return { success: true, data: res };
  } catch (err: any) {
    const msg = err instanceof Error ? err.message : "Không thể gửi mã xác nhận!";
    return { success: false, error: msg };
  }
}

export async function verifyOtp(email: string, otp: string) {
  try {
    const authUrl = getAuthApiUrl();
    const res = await api<VerifyOtpResponse>(authUrl, "/users/verify-otp", {
      method: "POST",
      body: JSON.stringify({ email, otp }),
      isPublic: true,
    });
    return { success: true, data: res };
  } catch (err: any) {
    const msg = err instanceof Error ? err.message : "Mã OTP không đúng hoặc đã hết hạn!";
    return { success: false, error: msg };
  }
}

export async function resetPassword(
  reset_token: string,
  new_password: string,
  confirm_password: string
) {
  try {
    const authUrl = getAuthApiUrl();
    const res = await api<{ message?: string }>(authUrl, "/users/reset-password", {
      method: "POST",
      body: JSON.stringify({ reset_token, new_password, confirm_password }),
      isPublic: true,
    });
    return { success: true, data: res };
  } catch (err: any) {
    const msg = err instanceof Error ? err.message : "Đổi mật khẩu thất bại!";
    return { success: false, error: msg };
  }
}