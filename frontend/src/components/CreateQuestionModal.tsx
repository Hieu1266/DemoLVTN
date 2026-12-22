"use client";

import React, { useEffect, useState } from "react";
import { X, Plus, Trash2, CheckCircle2 } from "lucide-react";

type QType =
  | "single_choice"
  | "multiple_select"
  | "true_false"
  | "fill_blank_text"
  | "fill_blank_select"
  | "essay";

interface Props {
  open: boolean;
  onClose: () => void;
  onSave: (payload: any) => Promise<void>;
  subjects: any[];
  chapters: any[];
  onSubjectChange: (subjectId: string) => void;
  onOpenSubjectModal: () => void;
  initialData?: any;
}

export default function CreateQuestionModal({
  open,
  onClose,
  onSave,
  subjects,
  chapters,
  onSubjectChange,
  onOpenSubjectModal,
  initialData,
}: Props) {
  const [subjectId, setSubjectId] = useState("");
  const [chapterId, setChapterId] = useState("");
  const [level, setLevel] = useState<"easy" | "medium" | "hard">("easy");
  const [qType, setQType] = useState<QType>("single_choice");
  const [content, setContent] = useState("");
  const [points, setPoints] = useState("1");
  const [saving, setSaving] = useState(false);

  const [options, setOptions] = useState([
    { id: "opt_1", text: "", isCorrect: true },
    { id: "opt_2", text: "", isCorrect: false },
  ]);

  const [statements, setStatements] = useState([
    { id: "stmt_1", text: "", isCorrect: true },
    { id: "stmt_2", text: "", isCorrect: false },
  ]);

  const [blanks, setBlanks] = useState([
    { id: "blank_1", options: ["", ""], correctAnswer: "", correctAnswers: [""] },
  ]);

  const [sampleAnswer, setSampleAnswer] = useState("");

  useEffect(() => {
    if (!open) return;
    if (initialData) {
      setSubjectId(initialData.subject_id || "");
      setChapterId(initialData.chapter_id || "");
      setLevel(initialData.level || "easy");
      setContent(initialData.content || "");
      setPoints(String(initialData.default_points ?? initialData.points ?? 1));
      const d = initialData.data || {};
      const qt = String(initialData.question_type || "single_choice");
      if (qt === "fill_blank") {
        setQType(d.mode === "select" ? "fill_blank_select" : "fill_blank_text");
      } else {
        setQType(qt as QType);
      }
      if (d.options?.length) setOptions(d.options);
      if (d.statements?.length) setStatements(d.statements);
      if (d.blanks?.length) {
        setBlanks(
          d.blanks.map((b: any, i: number) => ({
            id: b.id || `blank_${i + 1}`,
            options: Array.isArray(b.options) && b.options.length > 0 ? b.options : ["", ""],
            correctAnswer: b.correctAnswer || b.correctAnswers?.[0] || "",
            correctAnswers: b.correctAnswers || [],
          }))
        );
      }
      if (d.sample_answer) setSampleAnswer(d.sample_answer);
    } else {
      setContent("");
      setPoints("1");
      setOptions([
        { id: "opt_1", text: "", isCorrect: true },
        { id: "opt_2", text: "", isCorrect: false },
      ]);
      setStatements([
        { id: "stmt_1", text: "", isCorrect: true },
        { id: "stmt_2", text: "", isCorrect: false },
      ]);
      setBlanks([{ id: "blank_1", options: ["", ""], correctAnswer: "", correctAnswers: [""] }]);
      setSampleAnswer("");
    }
  }, [open, initialData]);

  if (!open) return null;

  async function handleSubmit() {
    if (!content.trim()) return alert("Vui lòng nhập nội dung câu hỏi.");

    let apiType = qType as string;
    let data: any = {};

    if (qType === "single_choice" || qType === "multiple_select") {
      if (!options.some((o) => o.isCorrect)) {
        return alert("Vui lòng chọn ít nhất 1 đáp án đúng.");
      }
      data = { options };
    } else if (qType === "true_false") {
      data = { statements };
    } else if (qType === "fill_blank_text") {
      apiType = "fill_blank";
      data = {
        mode: "text",
        blanks: blanks.map((b, i) => ({
          id: b.id || `blank_${i + 1}`,
          type: "text",
          correctAnswer: b.correctAnswer,
          correctAnswers: [b.correctAnswer].filter(Boolean),
        })),
      };
    } else if (qType === "fill_blank_select") {
      apiType = "fill_blank";
      const normalized = blanks.map((b, i) => {
        const cleanOpts = (b.options || []).map((x) => x.trim()).filter(Boolean);
        return {
          id: b.id || `blank_${i + 1}`,
          type: "select",
          options: cleanOpts,
          correctAnswer: b.correctAnswer,
          correctAnswers: [b.correctAnswer].filter(Boolean),
        };
      });
      if (normalized.some((b) => b.options.length < 2 || !b.correctAnswer)) {
        return alert("Mỗi ô trống cần ít nhất 2 lựa chọn và tích chọn 1 đáp án đúng.");
      }
      data = { mode: "select", blanks: normalized };
    } else if (qType === "essay") {
      data = { sample_answer: sampleAnswer };
    }

    setSaving(true);
    try {
      await onSave({
        chapter_id: chapterId || null,
        level,
        question_type: apiType,
        content: content.trim(),
        default_points: Number(points) || 1,
        points: Number(points) || 1,
        data,
      });
      onClose();
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 backdrop-blur-xs p-4">
      <div className="flex max-h-[90vh] w-full max-w-3xl flex-col overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-2xl">
        {/* HEADER */}
        <div className="flex items-start justify-between border-b border-slate-100 bg-gradient-to-r from-indigo-50/80 to-white px-6 py-4">
          <div>
            <h2 className="text-lg font-black text-slate-900">
              {initialData ? "Chỉnh sửa câu hỏi" : "Tạo câu hỏi mới"}
            </h2>
            <p className="text-xs text-slate-500">
              Gắn Môn / Chương / Mức độ để phục vụ sinh đề ngẫu nhiên theo ma trận
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-xl p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* BODY CUỘN RIÊNG */}
        <div className="flex-1 overflow-y-auto px-6 py-5 space-y-5">
          {/* MÔN / CHƯƠNG / MỨC ĐỘ */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <div className="mb-1 flex items-center justify-between">
                <label className="text-xs font-bold text-slate-700">Môn học</label>
                <button
                  type="button"
                  onClick={onOpenSubjectModal}
                  className="text-[11px] font-bold text-indigo-600 hover:underline"
                >
                  + Tạo mới
                </button>
              </div>
              <select
                value={subjectId}
                onChange={(e) => {
                  setSubjectId(e.target.value);
                  setChapterId("");
                  onSubjectChange(e.target.value);
                }}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-medium outline-none focus:border-indigo-500"
              >
                <option value="">-- Chọn môn học --</option>
                {subjects.map((s) => (
                  <option key={s.subject_id} value={s.subject_id}>
                    {s.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-1 block text-xs font-bold text-slate-700">Chương</label>
              <select
                value={chapterId}
                onChange={(e) => setChapterId(e.target.value)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-medium outline-none focus:border-indigo-500"
              >
                <option value="">-- Chọn chương --</option>
                {chapters.map((c) => (
                  <option key={c.chapter_id} value={c.chapter_id}>
                    Chương {c.order_no}: {c.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-1 block text-xs font-bold text-slate-700">Mức độ</label>
              <select
                value={level}
                onChange={(e) => setLevel(e.target.value as any)}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-bold outline-none focus:border-indigo-500"
              >
                <option value="easy">Dễ</option>
                <option value="medium">Trung bình</option>
                <option value="hard">Khó</option>
              </select>
            </div>
          </div>

          {/* CHỌN DẠNG CÂU HỎI */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {[
              {
                title: "TRẮC NGHIỆM",
                items: [
                  { id: "single_choice", label: "1 Đáp án" },
                  { id: "multiple_select", label: "Nhiều đáp án" },
                  { id: "true_false", label: "Đúng / Sai" },
                ],
              },
              {
                title: "ĐIỀN KHUYẾT",
                items: [
                  { id: "fill_blank_text", label: "Nhập chữ (chấm tay)" },
                  { id: "fill_blank_select", label: "Chọn trắc nghiệm" },
                ],
              },
              {
                title: "TỰ LUẬN",
                items: [{ id: "essay", label: "Viết tự luận" }],
              },
            ].map((group) => (
              <div
                key={group.title}
                className="rounded-2xl border border-slate-200/80 bg-slate-50/70 p-2.5 space-y-1.5"
              >
                <div className="px-2 text-[10px] font-black uppercase tracking-wider text-slate-400">
                  {group.title}
                </div>
                {group.items.map((it) => {
                  const active = qType === it.id;
                  return (
                    <button
                      key={it.id}
                      type="button"
                      onClick={() => setQType(it.id as QType)}
                      className={`w-full rounded-xl px-3 py-2 text-left text-xs font-bold transition ${
                        active
                          ? "bg-white text-indigo-700 ring-2 ring-indigo-500 shadow-2xs"
                          : "text-slate-600 hover:bg-white/80"
                      }`}
                    >
                      {it.label}
                    </button>
                  );
                })}
              </div>
            ))}
          </div>

          {/* NỘI DUNG + THANG ĐIỂM */}
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <textarea
              rows={3}
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder={
                qType.startsWith("fill_blank")
                  ? "Ví dụ: Thủ đô của Việt Nam là [blank_1]..."
                  : "Nhập nội dung câu hỏi..."
              }
              className="sm:col-span-3 rounded-2xl border border-slate-200 p-3.5 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
            <div className="flex flex-col items-center justify-center rounded-2xl border border-slate-200 bg-slate-50 p-3">
              <span className="mb-1 text-[10px] font-black uppercase text-slate-400">
                Thang điểm
              </span>
              <input
                type="number"
                min={0.25}
                step={0.25}
                value={points}
                onChange={(e) => setPoints(e.target.value)}
                className="w-20 rounded-xl border border-slate-200 bg-white px-2 py-1.5 text-center text-base font-black text-indigo-700 outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          {/* KHU VỰC ĐÁP ÁN */}
          <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-4 space-y-3">
            {(qType === "single_choice" || qType === "multiple_select") && (
              <>
                {options.map((opt, idx) => (
                  <div key={opt.id} className="flex items-center gap-2.5">
                    <input
                      type={qType === "single_choice" ? "radio" : "checkbox"}
                      checked={opt.isCorrect}
                      onChange={() => {
                        if (qType === "single_choice") {
                          setOptions(options.map((o, i) => ({ ...o, isCorrect: i === idx })));
                        } else {
                          setOptions(
                            options.map((o, i) => (i === idx ? { ...o, isCorrect: !o.isCorrect } : o))
                          );
                        }
                      }}
                      className="h-4 w-4 cursor-pointer accent-indigo-600"
                    />
                    <input
                      type="text"
                      value={opt.text}
                      onChange={(e) =>
                        setOptions(
                          options.map((o, i) => (i === idx ? { ...o, text: e.target.value } : o))
                        )
                      }
                      placeholder={`Lựa chọn ${idx + 1}`}
                      className="flex-1 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-500"
                    />
                    {options.length > 2 && (
                      <button
                        type="button"
                        onClick={() => setOptions(options.filter((_, i) => i !== idx))}
                        className="rounded-lg p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    )}
                  </div>
                ))}
                <button
                  type="button"
                  onClick={() =>
                    setOptions([
                      ...options,
                      { id: `opt_${Date.now()}`, text: "", isCorrect: false },
                    ])
                  }
                  className="inline-flex items-center gap-1 text-xs font-bold text-indigo-600 hover:underline"
                >
                  <Plus className="h-3.5 w-3.5" /> Thêm lựa chọn
                </button>
              </>
            )}

            {qType === "true_false" && (
              <>
                {statements.map((st, idx) => (
                  <div key={st.id} className="flex items-center gap-2.5">
                    <input
                      type="text"
                      value={st.text}
                      onChange={(e) =>
                        setStatements(
                          statements.map((s, i) => (i === idx ? { ...s, text: e.target.value } : s))
                        )
                      }
                      placeholder={`Mệnh đề ${idx + 1}`}
                      className="flex-1 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-500"
                    />
                    <select
                      value={st.isCorrect ? "true" : "false"}
                      onChange={(e) =>
                        setStatements(
                          statements.map((s, i) =>
                            i === idx ? { ...s, isCorrect: e.target.value === "true" } : s
                          )
                        )
                      }
                      className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-bold"
                    >
                      <option value="true">Đúng</option>
                      <option value="false">Sai</option>
                    </select>
                  </div>
                ))}
                <button
                  type="button"
                  onClick={() =>
                    setStatements([
                      ...statements,
                      { id: `stmt_${Date.now()}`, text: "", isCorrect: true },
                    ])
                  }
                  className="inline-flex items-center gap-1 text-xs font-bold text-indigo-600 hover:underline"
                >
                  <Plus className="h-3.5 w-3.5" /> Thêm mệnh đề
                </button>
              </>
            )}

            {qType === "fill_blank_select" && (
              <div className="space-y-3">
                <p className="text-[11px] font-medium text-slate-500">
                  Tích vào nút tròn xanh bên trái để chọn <strong>đáp án đúng</strong> cho từng ô trống.
                </p>
                {blanks.map((b, bIdx) => (
                  <div
                    key={b.id}
                    className="space-y-2.5 rounded-xl border border-indigo-100 bg-white p-3.5"
                  >
                    <div className="flex items-center justify-between">
                      <span className="rounded-md bg-indigo-50 px-2 py-0.5 text-[11px] font-black text-indigo-700">
                        Ô trống [{b.id}]
                      </span>
                      {blanks.length > 1 && (
                        <button
                          type="button"
                          onClick={() => setBlanks(blanks.filter((_, i) => i !== bIdx))}
                          className="text-xs font-bold text-rose-500 hover:underline"
                        >
                          Xóa ô
                        </button>
                      )}
                    </div>

                    {(b.options || []).map((optText, oIdx) => {
                      const isCorrect = Boolean(optText) && b.correctAnswer === optText;
                      return (
                        <div key={oIdx} className="flex items-center gap-2.5">
                          <input
                            type="radio"
                            name={`blank_correct_${bIdx}`}
                            checked={isCorrect}
                            onChange={() =>
                              setBlanks(
                                blanks.map((item, i) =>
                                  i === bIdx ? { ...item, correctAnswer: optText } : item
                                )
                              )
                            }
                            className="h-4 w-4 cursor-pointer accent-emerald-600"
                            title="Chọn làm đáp án đúng"
                          />
                          <input
                            type="text"
                            value={optText}
                            onChange={(e) => {
                              const nextText = e.target.value;
                              setBlanks(
                                blanks.map((item, i) => {
                                  if (i !== bIdx) return item;
                                  const nextOpts = [...(item.options || [])];
                                  const wasCorrect = item.correctAnswer === nextOpts[oIdx];
                                  nextOpts[oIdx] = nextText;
                                  return {
                                    ...item,
                                    options: nextOpts,
                                    correctAnswer: wasCorrect ? nextText : item.correctAnswer,
                                  };
                                })
                              );
                            }}
                            placeholder={`Đáp án lựa chọn ${oIdx + 1}`}
                            className={`flex-1 rounded-lg border px-3 py-2 text-xs outline-none transition ${
                              isCorrect
                                ? "border-emerald-400 bg-emerald-50/40 font-semibold text-emerald-900"
                                : "border-slate-200 focus:border-indigo-500"
                            }`}
                          />
                          {(b.options || []).length > 2 && (
                            <button
                              type="button"
                              onClick={() =>
                                setBlanks(
                                  blanks.map((item, i) =>
                                    i === bIdx
                                      ? {
                                          ...item,
                                          options: (item.options || []).filter((_, k) => k !== oIdx),
                                        }
                                      : item
                                  )
                                )
                              }
                              className="rounded-lg p-1 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          )}
                        </div>
                      );
                    })}

                    <button
                      type="button"
                      onClick={() =>
                        setBlanks(
                          blanks.map((item, i) =>
                            i === bIdx
                              ? { ...item, options: [...(item.options || []), ""] }
                              : item
                          )
                        )
                      }
                      className="inline-flex items-center gap-1 text-[11px] font-bold text-indigo-600 hover:underline"
                    >
                      <Plus className="h-3 w-3" /> Thêm phương án cho ô này
                    </button>
                  </div>
                ))}

                <button
                  type="button"
                  onClick={() =>
                    setBlanks([
                      ...blanks,
                      {
                        id: `blank_${blanks.length + 1}`,
                        options: ["", ""],
                        correctAnswer: "",
                        correctAnswers: [""],
                      },
                    ])
                  }
                  className="inline-flex items-center gap-1 text-xs font-bold text-indigo-600 hover:underline"
                >
                  <Plus className="h-3.5 w-3.5" /> Thêm ô trống
                </button>
              </div>
            )}

            {qType === "fill_blank_text" && (
              <div className="space-y-2">
                <label className="block text-xs font-bold text-slate-600">
                  Gợi ý đáp án đúng (để giảng viên đối chiếu khi chấm tay):
                </label>
                <input
                  type="text"
                  value={blanks[0]?.correctAnswer || ""}
                  onChange={(e) =>
                    setBlanks([
                      {
                        id: "blank_1",
                        options: [],
                        correctAnswer: e.target.value,
                        correctAnswers: [e.target.value],
                      },
                    ])
                  }
                  placeholder="Nhập đáp án mẫu..."
                  className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs outline-none focus:border-indigo-500"
                />
              </div>
            )}

            {qType === "essay" && (
              <div className="space-y-2">
                <label className="block text-xs font-bold text-slate-600">
                  Đáp án mẫu / Rubric chấm điểm (tùy chọn):
                </label>
                <textarea
                  rows={3}
                  value={sampleAnswer}
                  onChange={(e) => setSampleAnswer(e.target.value)}
                  placeholder="Nhập ý chính để giảng viên đối chiếu khi chấm tay..."
                  className="w-full rounded-xl border border-slate-200 bg-white p-3 text-xs outline-none focus:border-indigo-500"
                />
              </div>
            )}
          </div>
        </div>

        {/* FOOTER STICKY */}
        <div className="flex items-center justify-end gap-3 border-t border-slate-100 bg-slate-50 px-6 py-3.5">
          <button
            type="button"
            onClick={onClose}
            className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-100"
          >
            Hủy bỏ
          </button>
          <button
            type="button"
            onClick={handleSubmit}
            disabled={saving}
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-5 py-2 text-xs font-bold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-60"
          >
            <CheckCircle2 className="h-4 w-4" />
            {saving ? "Đang lưu..." : initialData ? "Cập nhật câu hỏi" : "Lưu thay đổi"}
          </button>
        </div>
      </div>
    </div>
  );
} 