// "use client";

// import { useState } from "react";
// import Link from "next/link";
// import AuthShell from "@/src/components/AuthShell";
// import { AuthButton, AuthField, LockIcon, MailIcon, Rise } from "@/src/components/AuthField";
// import { login } from "@/src/actions/auth";
// import { homeByRole, saveSession } from "@/src/lib/session";
// import { errorBox } from "@/src/lib/ui";

// export default function LoginPage() {
//   const [email, setEmail] = useState("");
//   const [password, setPassword] = useState("");
//   const [showPw, setShowPw] = useState(false);
//   const [error, setError] = useState("");
//   const [loading, setLoading] = useState(false);

//   async function onSubmit(e: React.FormEvent) {
//     e.preventDefault();
//     setError("");
//     setLoading(true);

//     try {
//       const res = await login(email, password);

//       // 🔴 NẾU THẤT BẠI: Hứng thông báo lỗi và hiển thị lên giao diện
//       if (!res.success) {
//         setError(res.error || "Nhập sai mật khẩu hoặc email!");
//         setLoading(false);
//         return;
//       }

//       // 🟢 NẾU THÀNH CÔNG: Lưu session và chuyển hướng
//       const data = res.data;
//       if (data?.access_token && data?.user) {
//         saveSession(data.access_token, data.user);
//       }

//       const targetUrl = homeByRole(data?.user?.role);
//       window.location.href = targetUrl;
//     } catch (err: any) {
//       setError("Có lỗi kết nối xảy ra. Vui lòng thử lại!");
//       setLoading(false);
//     }
//   }

//   return (
//     <AuthShell
//       title="Chào mừng trở lại"
//       subtitle="Đăng nhập để tiếp tục vào hệ thống thi"
//       tagline="Vào phòng thi chỉ trong vài giây"
//     >
//       <form onSubmit={onSubmit} className="space-y-5">
//         {error && <div className={errorBox}>{error}</div>}

//         <Rise i={1}>
//           <AuthField 
//             label="Email" 
//             icon={<MailIcon />} 
//             type="email" 
//             required 
//             placeholder="email@example.com" 
//             value={email} 
//             onChange={(e) => setEmail(e.target.value)} 
//           />
//         </Rise>

//         <Rise i={2}>
//           <AuthField
//             label="Mật khẩu"
//             icon={<LockIcon />}
//             type={showPw ? "text" : "password"}
//             required
//             placeholder="Nhập mật khẩu"
//             value={password}
//             onChange={(e) => setPassword(e.target.value)}
//             suffix={
//               <button 
//                 type="button" 
//                 onClick={() => setShowPw(!showPw)} 
//                 className="text-xs font-medium opacity-60 hover:opacity-100"
//               >
//                 {showPw ? "Ẩn" : "Hiện"}
//               </button>
//             }
//           />
//         </Rise>

//         <Rise i={3}>
//           <AuthButton loading={loading}>
//             {loading ? "Đang đăng nhập..." : "Đăng nhập"}
//           </AuthButton>
//         </Rise>

//         <Rise i={4}>
//           <p className="text-center text-sm opacity-80">
//             Chưa có tài khoản?{" "}
//             <Link href="/register" className="font-semibold text-indigo-600 hover:underline dark:text-indigo-300">
//               Đăng ký ngay
//             </Link>
//           </p>
//         </Rise>
//       </form>
//     </AuthShell>
//   );
// }



// ____code mới


"use client";

import { useState } from "react";
import Link from "next/link";
import AuthShell from "@/src/components/AuthShell";
import { AuthButton, AuthField, LockIcon, MailIcon, Rise } from "@/src/components/AuthField";
import { login } from "@/src/actions/auth";
import { homeByRole, saveSession } from "@/src/lib/session";
import { errorBox } from "@/src/lib/ui";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPw, setShowPw] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await login(email, password);

      if (!res.success) {
        setError(res.error || "Nhập sai mật khẩu hoặc email!");
        setLoading(false);
        return;
      }

      const data = res.data;
      if (data?.access_token && data?.user) {
        saveSession(data.access_token, data.user);
      }

      const targetUrl = homeByRole(data?.user?.role);
      window.location.href = targetUrl;
    } catch (err: any) {
      setError("Có lỗi kết nối xảy ra. Vui lòng thử lại!");
      setLoading(false);
    }
  }

  return (
    <AuthShell
      title="Chào mừng trở lại"
      subtitle="Đăng nhập để tiếp tục vào hệ thống thi"
      tagline="Vào phòng thi chỉ trong vài giây"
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
          <AuthField
            label="Mật khẩu"
            icon={<LockIcon />}
            type={showPw ? "text" : "password"}
            required
            placeholder="Nhập mật khẩu"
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
          <div className="mt-2 flex justify-end">
            <Link
              href="/forgot-password"
              className="text-xs font-medium text-indigo-600 hover:underline dark:text-indigo-300"
            >
              Quên mật khẩu?
            </Link>
          </div>
        </Rise>

        <Rise i={3}>
          <AuthButton loading={loading}>
            {loading ? "Đang đăng nhập..." : "Đăng nhập"}
          </AuthButton>
        </Rise>

        <Rise i={4}>
          <p className="text-center text-sm opacity-80">
            Chưa có tài khoản?{" "}
            <Link
              href="/register"
              className="font-semibold text-indigo-600 hover:underline dark:text-indigo-300"
            >
              Đăng ký ngay
            </Link>
          </p>
        </Rise>
      </form>
    </AuthShell>
  );
}