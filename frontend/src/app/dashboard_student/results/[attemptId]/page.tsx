// "use client";

// import { useEffect, useState } from "react";
// import Link from "next/link";
// import { useParams } from "next/navigation";
// import { getResult } from "@/src/actions/exam";
// import { errMsg } from "@/src/lib/api";
// import { fmtDate } from "@/src/lib/ui";

// function tryParseJson(val: any) {
//   if (typeof val !== "string") return val;
//   const trimmed = val.trim();
//   if (
//     (trimmed.startsWith("{") && trimmed.endsWith("}")) ||
//     (trimmed.startsWith("[") && trimmed.endsWith("]"))
//   ) {
//     try {
//       return JSON.parse(trimmed);
//     } catch {
//       return val;
//     }
//   }
//   return val;
// }

// export default function ResultDetailPage() {
//   const { attemptId } = useParams<{ attemptId: string }>();
//   const [res, setRes] = useState<any | null>(null);
//   const [error, setError] = useState("");

//   useEffect(() => {
//     if (!attemptId) return;
//     getResult(attemptId)
//       .then(setRes)
//       .catch((e) => setError(errMsg(e)));
//   }, [attemptId]);

//   if (error) {
//     return (
//       <div className="mx-auto max-w-xl py-16 text-center">
//         <div className="rounded-3xl border border-rose-200 bg-rose-50 p-6 text-xs font-bold text-rose-600 shadow-2xs">
//           {error}
//         </div>
//       </div>
//     );
//   }

//   if (!res) {
//     return (
//       <div className="mx-auto max-w-xl py-24 text-center">
//         <p className="text-xs font-bold text-slate-400 animate-pulse">Đang tải kết quả bài thi...</p>
//       </div>
//     );
//   }

//   const score = res.total_score ?? res.score ?? 0;
//   const maxScore = res.max_score ?? res.total_points ?? 10;
//   const submittedAt = res.submitted_at || res.completed_at;
//   const isPending = res.status === "NEEDS_GRADING";
//   const percent = maxScore > 0 ? Math.round((score / maxScore) * 100) : 0;

//   // Hàm hiển thị đáp án sinh viên trực quan cho mọi loại câu hỏi
//   const renderUserAnswer = (a: any) => {
//     const rawAns = a.user_answer ?? a.student_answer ?? a.answer;
//     if (rawAns === null || rawAns === undefined || rawAns === "") {
//       return <span className="italic text-slate-400">(Bỏ trống)</span>;
//     }

//     const parsed = tryParseJson(rawAns);
//     const qType = (a.type || a.question_type || "").toLowerCase();
//     const qData = a.data || {};
//     const opts = a.options || qData.options || [];
//     const stmts = a.statements || qData.statements || [];
//     const blanks = a.blanks || qData.blanks || [];

//     // 1. Câu hỏi Đúng / Sai nhiều mệnh đề
//     if (qType === "true_false" && typeof parsed === "object" && !Array.isArray(parsed)) {
//       if (stmts.length > 0) {
//         return (
//           <div className="space-y-2 pt-1">
//             {stmts.map((s: any, idx: number) => {
//               const val = parsed[s.id];
//               return (
//                 <div
//                   key={s.id || idx}
//                   className="flex items-center justify-between gap-3 rounded-xl bg-white px-3.5 py-2 border border-slate-200/80"
//                 >
//                   <span className="text-slate-700 font-medium">
//                     <b className="text-indigo-600 mr-1.5">{String.fromCharCode(97 + idx)})</b>
//                     {s.text}
//                   </span>
//                   <span
//                     className={`rounded-md px-2.5 py-0.5 text-[10px] font-black uppercase shrink-0 ${
//                       val === true
//                         ? "bg-emerald-100 text-emerald-700"
//                         : val === false
//                         ? "bg-rose-100 text-rose-700"
//                         : "bg-slate-100 text-slate-400"
//                     }`}
//                   >
//                     {val === true ? "ĐÚNG" : val === false ? "SAI" : "(Chưa chọn)"}
//                   </span>
//                 </div>
//               );
//             })}
//           </div>
//         );
//       }

//       return (
//         <div className="space-y-1">
//           {Object.entries(parsed).map(([k, v], idx) => (
//             <div key={k}>
//               Mệnh đề #{idx + 1}: <b>{v === true ? "ĐÚNG" : v === false ? "SAI" : String(v)}</b>
//             </div>
//           ))}
//         </div>
//       );
//     }

//     // 2. Trắc nghiệm 1 đáp án
//     if (qType === "single_choice" || qType.includes("single")) {
//       if (Array.isArray(opts) && opts.length > 0) {
//         const foundOpt = opts.find(
//           (o: any, idx: number) =>
//             String(o?.id) === String(parsed) ||
//             String(idx) === String(parsed) ||
//             (typeof o === "string" && o === parsed) ||
//             (o?.text && o.text === parsed)
//         );

//         if (foundOpt) {
//           const idx = opts.indexOf(foundOpt);
//           const letter = String.fromCharCode(65 + (idx >= 0 ? idx : 0));
//           const text = typeof foundOpt === "string" ? foundOpt : foundOpt.text || foundOpt.id;
//           return `${letter}. ${text}`;
//         }
//       }

//       const idx = Number(parsed);
//       if (!isNaN(idx) && idx >= 0) {
//         return `${String.fromCharCode(65 + idx)}`;
//       }
//     }

//     // 3. Trắc nghiệm nhiều đáp án
//     if ((qType === "multiple_select" || qType.includes("multiple")) && Array.isArray(parsed)) {
//       if (Array.isArray(opts) && opts.length > 0) {
//         return parsed
//           .map((ansId: any) => {
//             const idx = opts.findIndex(
//               (o: any, i: number) => String(o?.id) === String(ansId) || String(i) === String(ansId)
//             );
//             if (idx >= 0) {
//               const text = typeof opts[idx] === "string" ? opts[idx] : opts[idx].text;
//               return `${String.fromCharCode(65 + idx)}. ${text}`;
//             }
//             return String(ansId);
//           })
//           .join(", ");
//       }
//       return parsed.join(", ");
//     }

//     // 4. Điền khuyết nhiều ô trống
//     if (qType.includes("fill") && typeof parsed === "object" && !Array.isArray(parsed)) {
//       return Object.entries(parsed)
//         .map(([bId, val], idx) => {
//           const bIdx = blanks.findIndex((b: any) => String(b.id) === String(bId));
//           const label = bIdx >= 0 ? `Ô #${bIdx + 1}` : `Ô #${idx + 1}`;
//           return `${label}: ${val || "(Bỏ trống)"}`;
//         })
//         .join(" | ");
//     }

//     if (Array.isArray(parsed)) return parsed.join(", ");
//     if (typeof parsed === "object") return JSON.stringify(parsed);
//     return String(parsed);
//   };

//   return (
//     <div className="mx-auto max-w-4xl space-y-6 py-8 px-4">
//       <div>
//         <Link
//           href="/dashboard_student/results"
//           className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-bold text-slate-700 shadow-2xs hover:bg-slate-50 transition"
//         >
//           ← Danh sách kết quả
//         </Link>
//       </div>

//       {/* BANNER ĐIỂM TỔNG TỰ ĐỘNG QUY ĐỔI THANG 10 */}
//       <div className="relative overflow-hidden rounded-3xl border border-indigo-100 bg-gradient-to-br from-indigo-600 via-indigo-700 to-violet-800 p-8 text-white shadow-xl">
//         <div className="relative z-10 flex flex-col justify-between gap-6 sm:flex-row sm:items-center">
//           <div className="space-y-2">
//             <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-[11px] font-bold backdrop-blur-md">
//               Nộp lúc: {fmtDate(submittedAt)}
//             </span>
//             <h1 className="text-2xl font-black">{res.exam_name}</h1>
//             <p className="text-xs font-medium text-indigo-200">
//               {isPending
//                 ? "Bài thi có câu tự luận/điền khuyết đang chờ chấm (Điểm hiển thị là điểm tạm tính)"
//                 : "Đã hoàn tất chấm điểm"}
//             </p>
//           </div>

//           <div className="flex items-center gap-4 rounded-2xl bg-white/10 p-4 backdrop-blur-md shrink-0">
//             <div className="text-right">
//               <span className="block text-[10px] font-bold uppercase text-indigo-200">
//                 {isPending ? "Điểm tạm tính (Thang 10)" : "Điểm quy đổi (Thang 10)"}
//               </span>
//               <div className="font-mono text-3xl font-black">
//                 {score} <span className="text-sm font-semibold text-indigo-200">/ {maxScore}</span>
//               </div>
//             </div>
//             <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-white text-indigo-600 font-black text-sm shadow-md">
//               {percent}%
//             </div>
//           </div>
//         </div>
//       </div>

//       {/* CHI TIẾT BÀI LÀM TỪNG CÂU */}
//       {res.answers && (
//         <div className="space-y-4">
//           <h2 className="text-sm font-bold uppercase tracking-wider text-slate-400">Chi tiết bài làm từng câu</h2>

//           {res.answers.map((a: any, i: number) => {
//             const earned = a.points_earned ?? a.earned_points ?? a.score ?? 0;
//             const maxPts = a.points ?? a.max_points ?? 1;
//             const isCorrect = a.is_correct;

//             return (
//               <div key={a.question_id || i} className="rounded-3xl border border-slate-200/80 bg-white p-6 shadow-2xs space-y-4">
//                 <div className="flex items-start justify-between gap-4">
//                   <div className="flex items-start gap-3">
//                     <span className="flex h-6 w-6 items-center justify-center rounded-lg bg-slate-900 text-xs font-bold text-white shrink-0 mt-0.5">
//                       #{i + 1}
//                     </span>
//                     <p className="text-xs font-bold text-slate-800 leading-relaxed">{a.content}</p>
//                   </div>

//                   {/* HIỂN THỊ CHÍNH XÁC BADGE */}
//                   <div className="shrink-0">
//                     {isCorrect === true && (
//                       <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-3 py-1 text-[11px] font-bold text-emerald-700 border border-emerald-200">
//                         ✓ Đúng ({earned}/{maxPts} đ)
//                       </span>
//                     )}

//                     {isCorrect === false && (
//                       <span className="inline-flex items-center gap-1 rounded-full bg-rose-50 px-3 py-1 text-[11px] font-bold text-rose-700 border border-rose-200">
//                         ✕ Sai ({earned}/{maxPts} đ)
//                       </span>
//                     )}

//                     {(isCorrect === null || isCorrect === undefined) && (
//                       <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-3 py-1 text-[11px] font-bold text-amber-700 border border-amber-200/80">
//                         ⏳ Chờ giảng viên chấm ({earned}/{maxPts} đ)
//                       </span>
//                     )}
//                   </div>
//                 </div>

//                 <div className="rounded-2xl border border-slate-100 bg-slate-50/60 p-4 space-y-1">
//                   <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Bạn trả lời:</span>
//                   <div className="text-xs font-semibold text-slate-800 whitespace-pre-wrap">
//                     {renderUserAnswer(a)}
//                   </div>
//                 </div>
//               </div>
//             );
//           })}
//         </div>
//       )}
//     </div>
//   );
// }


// _______________________________code mới ___________________




"use client";

import React, { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/src/lib/api";
const EXAM_API = process.env.NEXT_PUBLIC_EXAM_API_URL || "/api/exams";

function formatStudentAnswer(ans: any): string {
  const raw = ans.student_answer;
  if (raw === null || raw === undefined || raw === "") return "(Bỏ trống)";

  const options = ans.options || ans.data?.options || [];
  if (Array.isArray(options) && options.length > 0) {
    const map = new Map<string, string>();
    for (const o of options) {
      if (o?.id) map.set(String(o.id), String(o.text ?? o.id));
    }
    if (typeof raw === "string" && map.has(raw)) {
      return map.get(raw) || raw;
    }
    if (Array.isArray(raw)) {
      return raw.map((id) => map.get(String(id)) || String(id)).join(", ");
    }
  }

  return typeof raw === "object" ? JSON.stringify(raw) : String(raw);
}

export default function StudentResultDetailPage() {
  const params = useParams();
  const router = useRouter();
  const attemptId = String(params?.attemptId || "");

  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!attemptId) return;
    let active = true;

    async function load() {
      setLoading(true);
      setError("");
      try {
        const res = await api<any>(EXAM_API, `/attempts/${attemptId}/result`);
        if (active) setResult(res?.data ?? res);
      } catch (err: any) {
        if (active) {
          setError(err?.response?.data?.detail || err?.message || "Không tải được kết quả bài thi.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    load();
    return () => {
      active = false;
    };
  }, [attemptId]);

  if (loading) {
    return (
      <div className="mx-auto max-w-4xl py-16 px-4 text-center text-xs font-bold text-slate-400">
        Đang tải kết quả bài thi...
      </div>
    );
  }

  if (error || !result) {
    return (
      <div className="mx-auto max-w-4xl py-16 px-4 text-center space-y-4">
        <p className="text-sm font-bold text-rose-600">{error || "Không tìm thấy kết quả."}</p>
        <button
          type="button"
          onClick={() => router.push("/dashboard_student/results")}
          className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-50"
        >
          ← Danh sách kết quả
        </button>
      </div>
    );
  }

  const score = Number(result.total_score ?? result.score ?? 0);
  const maxScore = Number(result.max_score ?? 10);
  const percent = maxScore > 0 ? Math.round((score / maxScore) * 100) : 0;
  const isNeedsGrading = String(result.status || "").toUpperCase() === "NEEDS_GRADING";

  const submittedText = result.submitted_at
    ? new Date(result.submitted_at).toLocaleString("vi-VN")
    : "";

  return (
    <div className="mx-auto max-w-4xl space-y-6 py-6 px-4">
      <button
        type="button"
        onClick={() => router.push("/dashboard_student/results")}
        className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-bold text-slate-700 shadow-2xs hover:bg-slate-50 transition"
      >
        ← Danh sách kết quả
      </button>

      {/* CARD TỔNG ĐIỂM */}
      <div className="rounded-3xl bg-gradient-to-r from-indigo-600 via-violet-600 to-purple-600 p-6 sm:p-8 text-white shadow-xl flex flex-wrap items-center justify-between gap-6">
        <div className="space-y-2">
          {submittedText && (
            <span className="inline-block rounded-full bg-white/15 px-3 py-1 text-[11px] font-bold backdrop-blur-xs">
              Nộp lúc: {submittedText}
            </span>
          )}
          <h1 className="text-2xl sm:text-3xl font-black tracking-tight">{result.exam_name}</h1>
          <p className="text-xs font-semibold text-indigo-100">
            {isNeedsGrading ? "Đang chờ giảng viên chấm câu tự luận" : "Đã hoàn tất chấm điểm"}
          </p>
        </div>

        <div className="rounded-2xl bg-white/15 px-6 py-4 backdrop-blur-xs border border-white/20 flex items-center gap-5">
          <div>
            <span className="text-[10px] font-black uppercase tracking-wider text-indigo-100 block">
              Điểm quy đổi (Thang 10)
            </span>
            <span className="text-3xl font-black">
              {score} <span className="text-lg font-bold text-indigo-200">/ {maxScore}</span>
            </span>
          </div>
          <div className="h-12 w-12 rounded-full bg-white text-indigo-700 flex items-center justify-center text-xs font-black">
            {percent}%
          </div>
        </div>
      </div>

      {/* CHI TIẾT TỪNG CÂU (THEO CẤU HÌNH GIẢNG VIÊN) */}
      {!result.allow_review_answers ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-2xs">
          <p className="text-sm font-bold text-slate-700">
            Giảng viên đã tắt chế độ xem lại đáp án chi tiết cho đề thi này.
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Điểm số của bạn đã được ghi nhận ở phía trên.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          <h2 className="text-xs font-black uppercase tracking-wider text-slate-400">
            Chi tiết bài làm từng câu
          </h2>

          {(result.answers || []).map((ans: any, idx: number) => {
            const qType = String(ans.question_type || "").toLowerCase();
            const qMode = String(ans.data?.mode || ans.mode || "").toLowerCase();
            const isManualType =
              qType === "essay" ||
              qType === "fill_blank_text" ||
              (qType === "fill_blank" && qMode === "text");

            const isPending = isManualType && ans.is_correct === null;
            const isCorrect = ans.is_correct === true;
            const isEmpty =
              ans.student_answer === null ||
              ans.student_answer === undefined ||
              ans.student_answer === "";

            const badge = isPending
              ? {
                  label: `⏳ Chờ giảng viên chấm (${ans.earned_points || 0}/${ans.points} đ)`,
                  cls: "bg-amber-50 text-amber-700 border-amber-200",
                }
              : isCorrect
              ? {
                  label: `✓ Đúng (+${ans.earned_points}/${ans.points} đ)`,
                  cls: "bg-emerald-50 text-emerald-700 border-emerald-200",
                }
              : {
                  label: isEmpty
                    ? `Bỏ trống (0/${ans.points} đ)`
                    : `✕ Sai (0/${ans.points} đ)`,
                  cls: "bg-rose-50 text-rose-700 border-rose-200",
                };

            return (
              <div
                key={ans.question_id || idx}
                className="rounded-2xl border border-slate-200 bg-white p-5 space-y-3 shadow-2xs"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="flex items-start gap-2.5 flex-1">
                    <span className="flex h-6 min-w-6 items-center justify-center rounded-md bg-slate-900 px-1.5 text-[10px] font-bold text-white">
                      #{idx + 1}
                    </span>
                    <p className="text-sm font-bold text-slate-900">{ans.content}</p>
                  </div>
                  <span
                    className={`rounded-lg border px-2.5 py-1 text-[11px] font-bold shrink-0 ${badge.cls}`}
                  >
                    {badge.label}
                  </span>
                </div>

                <div className="rounded-xl bg-slate-50 border border-slate-100 px-3.5 py-2.5 text-xs">
                  <span className="font-bold text-slate-400 uppercase text-[10px] block mb-1">
                    Bạn trả lời:
                  </span>
                  <span className="font-medium text-slate-700">
                    {formatStudentAnswer(ans)}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}