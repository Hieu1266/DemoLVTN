"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import AuthShell from "@/src/components/AuthShell";
import { AuthButton, AuthField, LockIcon, Rise } from "@/src/components/AuthField";
import { forgotPassword, verifyOtp } from "@/src/actions/auth";
import { errorBox } from "@/src/lib/ui";

export default function VerifyOtpPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [otp, setOtp] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [countdown, setCountdown] = useState(60);

  useEffect(() => {
    const savedEmail = sessionStorage.getItem("reset_email");
    if (!savedEmail) {
      router.replace("/forgot-password");
      return;
    }
    setEmail(savedEmail);
  }, [router]);

  useEffect(() => {
    if (countdown <= 0) return;
    const timer = setInterval(() => setCountdown((c) => c - 1), 1000);
    return () => clearInterval(timer);
  }, [countdown]);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await verifyOtp(email, otp);

      if (!res.success) {
        setError(res.error || "Mã OTP không đúng hoặc đã hết hạn!");
        setLoading(false);
        return;
      }

      if (res.data?.reset_token) {
        sessionStorage.setItem("reset_token", res.data.reset_token);
      }

      router.push("/reset-password");
    } catch (err: any) {
      setError("Có lỗi kết nối xảy ra. Vui lòng thử lại!");
      setLoading(false);
    }
  }

  async function onResend() {
    if (countdown > 0 || !email) return;
    setError("");

    try {
      const res = await forgotPassword(email);
      if (!res.success) {
        setError(res.error || "Gửi lại mã thất bại!");
        return;
      }
      setCountdown(60);
    } catch {
      setError("Có lỗi kết nối xảy ra. Vui lòng thử lại!");
    }
  }

  return (
    <AuthShell
      title="Xác thực OTP"
      subtitle={`Nhập mã 6 số đã được gửi tới ${email || "email của bạn"}`}
      tagline="Bước xác thực bảo mật"
    >
      <form onSubmit={onSubmit} className="space-y-5">
        {error && <div className={errorBox}>{error}</div>}

        <Rise i={1}>
          <AuthField
            label="Mã OTP"
            icon={<LockIcon />}
            type="text"
            inputMode="numeric"
            maxLength={6}
            required
            placeholder="Nhập 6 chữ số"
            value={otp}
            onChange={(e) => setOtp(e.target.value.replace(/\D/g, ""))}
          />
        </Rise>

        <Rise i={2}>
          <AuthButton loading={loading}>
            {loading ? "Đang xác thực..." : "Xác nhận mã"}
          </AuthButton>
        </Rise>

        <Rise i={3}>
          <div className="space-y-2 text-center text-sm opacity-80">
            <p>
              Chưa nhận được mã?{" "}
              <button
                type="button"
                disabled={countdown > 0}
                onClick={onResend}
                className="font-semibold text-indigo-600 hover:underline disabled:cursor-not-allowed disabled:opacity-50 dark:text-indigo-300"
              >
                {countdown > 0 ? `Gửi lại sau (${countdown}s)` : "Gửi lại mã"}
              </button>
            </p>
            <p>
              <Link href="/forgot-password" className="hover:underline">
                Đổi email khác
              </Link>
            </p>
          </div>
        </Rise>
      </form>
    </AuthShell>
  );
}