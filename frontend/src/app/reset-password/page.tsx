"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import AuthShell from "@/src/components/AuthShell";
import { AuthButton, AuthField, LockIcon, Rise } from "@/src/components/AuthField";
import { resetPassword } from "@/src/actions/auth";
import { errorBox } from "@/src/lib/ui";

export default function ResetPasswordPage() {
  const router = useRouter();
  const [token, setToken] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPw, setShowPw] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const savedToken = sessionStorage.getItem("reset_token");
    if (!savedToken) {
      router.replace("/forgot-password");
      return;
    }
    setToken(savedToken);
  }, [router]);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");

    if (password.length < 6) {
      setError("Mật khẩu mới phải có ít nhất 6 ký tự!");
      return;
    }

    if (password !== confirmPassword) {
      setError("Mật khẩu xác nhận không khớp!");
      return;
    }

    setLoading(true);

    try {
      const res = await resetPassword(token, password, confirmPassword);

      if (!res.success) {
        setError(res.error || "Đổi mật khẩu thất bại. Vui lòng thử lại!");
        setLoading(false);
        return;
      }

      sessionStorage.removeItem("reset_email");
      sessionStorage.removeItem("reset_token");

      router.push("/login");
    } catch (err: any) {
      setError("Có lỗi kết nối xảy ra. Vui lòng thử lại!");
      setLoading(false);
    }
  }

  return (
    <AuthShell
      title="Đặt lại mật khẩu"
      subtitle="Nhập mật khẩu mới cho tài khoản của bạn"
      tagline="Hoàn tất khôi phục tài khoản"
    >
      <form onSubmit={onSubmit} className="space-y-5">
        {error && <div className={errorBox}>{error}</div>}

        <Rise i={1}>
          <AuthField
            label="Mật khẩu mới"
            icon={<LockIcon />}
            type={showPw ? "text" : "password"}
            required
            placeholder="Nhập mật khẩu mới"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            suffix={
              <button
                type="button"
                onClick={() => setShowPw(!showPw)}
                className="text-xs font-medium opacity-60 hover:opacity-100"
              >
                {showPw ? "Ẩn" : "Hiện"}
              </button>
            }
          />
        </Rise>

        <Rise i={2}>
          <AuthField
            label="Xác nhận mật khẩu"
            icon={<LockIcon />}
            type={showPw ? "text" : "password"}
            required
            placeholder="Nhập lại mật khẩu mới"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
          />
        </Rise>

        <Rise i={3}>
          <AuthButton loading={loading}>
            {loading ? "Đang cập nhật..." : "Đổi mật khẩu"}
          </AuthButton>
        </Rise>

        <Rise i={4}>
          <p className="text-center text-sm opacity-80">
            <Link
              href="/login"
              className="font-semibold text-indigo-600 hover:underline dark:text-indigo-300"
            >
              Quay lại đăng nhập
            </Link>
          </p>
        </Rise>
      </form>
    </AuthShell>
  );
}