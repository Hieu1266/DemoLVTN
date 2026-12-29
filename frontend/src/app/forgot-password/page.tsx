"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import AuthShell from "@/src/components/AuthShell";
import { AuthButton, AuthField, MailIcon, Rise } from "@/src/components/AuthField";
import { forgotPassword } from "@/src/actions/auth";
import { errorBox } from "@/src/lib/ui";

export default function ForgotPasswordPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await forgotPassword(email);

      if (!res.success) {
        setError(res.error || "Không thể gửi mã xác nhận. Vui lòng thử lại!");
        setLoading(false);
        return;
      }

      sessionStorage.setItem("reset_email", email);
      router.push("/verify-otp");
    } catch (err: any) {
      setError("Có lỗi kết nối xảy ra. Vui lòng thử lại!");
      setLoading(false);
    }
  }

  return (
    <AuthShell
      title="Quên mật khẩu"
      subtitle="Nhập email đã đăng ký để nhận mã xác nhận OTP"
      tagline="Khôi phục tài khoản nhanh chóng"
    >
      <form onSubmit={onSubmit} className="space-y-5">
        {error && <div className={errorBox}>{error}</div>}

        <Rise i={1}>
          <AuthField
            label="Email"
            icon={<MailIcon />}
            type="email"
            required
            placeholder="email@example.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        </Rise>

        <Rise i={2}>
          <AuthButton loading={loading}>
            {loading ? "Đang gửi mã..." : "Gửi mã xác nhận"}
          </AuthButton>
        </Rise>

        <Rise i={3}>
          <p className="text-center text-sm opacity-80">
            Nhớ mật khẩu rồi?{" "}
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