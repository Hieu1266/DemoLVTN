"use client";

import React, { useEffect, useState } from "react";
import { X, Plus, Trash2 } from "lucide-react";
import { api } from "@/src/lib/api";
const EXAM_API = process.env.NEXT_PUBLIC_EXAM_API_URL || "/api/exams";

/** Helper tải danh sách môn học an toàn */
export async function loadSubjectsSafe(): Promise<any[]> {
  try {
    const res = await api<any>(EXAM_API, "/subjects/");
    const data = res?.data ?? res;
    return Array.isArray(data) ? data : [];
  } catch (err) {
    console.error("loadSubjectsSafe error:", err);
    return [];
  }
}

/** Helper tải danh sách chương theo môn học an toàn */
export async function loadChaptersSafe(subjectId?: string): Promise<any[]> {
  if (!subjectId) return [];
  try {
    const res = await api<any>(EXAM_API, `/subjects/${subjectId}/chapters`);
    const data = res?.data ?? res;
    return Array.isArray(data) ? data : [];
  } catch (err) {
    console.error("loadChaptersSafe error:", err);
    return [];
  }
}

interface Props {
  open?: boolean;
  isOpen?: boolean;
  onClose: () => void;
  onChanged?: () => void;
  onUpdated?: () => void;
}

export default function SubjectChapterManager({
  open,
  isOpen,
  onClose,
  onChanged,
  onUpdated,
}: Props) {
  // Tương thích cả 2 kiểu truyền prop: open={...} hoặc isOpen={...}
  const visible = Boolean(open ?? isOpen);

  const [subjects, setSubjects] = useState<any[]>([]);
  const [selectedSubjectId, setSelectedSubjectId] = useState("");
  const [chapters, setChapters] = useState<any[]>([]);

  const [subCode, setSubCode] = useState("");
  const [subName, setSubName] = useState("");
  const [chapName, setChapName] = useState("");
  const [chapOrder, setChapOrder] = useState("1");
  const [loading, setLoading] = useState(false);

  const notifyParent = () => {
    onChanged?.();
    onUpdated?.();
  };

  const loadSubjects = async () => {
    setLoading(true);
    try {
      const list = await loadSubjectsSafe();
      setSubjects(list);
      if (!selectedSubjectId && list.length > 0) {
        setSelectedSubjectId(String(list[0].subject_id));
      }
    } finally {
      setLoading(false);
    }
  };

  const loadChapters = async (subId: string) => {
    const list = await loadChaptersSafe(subId);
    setChapters(list);
    setChapOrder(String(list.length + 1));
  };

  useEffect(() => {
    if (visible) {
      loadSubjects();
    }
  }, [visible]);

  useEffect(() => {
    if (visible && selectedSubjectId) {
      loadChapters(selectedSubjectId);
    } else if (!selectedSubjectId) {
      setChapters([]);
    }
  }, [visible, selectedSubjectId]);

  if (!visible) return null;

  const handleAddSubject = async () => {
    if (!subCode.trim() || !subName.trim()) return;
    await api(EXAM_API, "/subjects/", {
      method: "POST",
      body: JSON.stringify({ code: subCode.trim(), name: subName.trim() }),
    });
    setSubCode("");
    setSubName("");
    await loadSubjects();
    notifyParent();
  };

  const handleDeleteSubject = async (id: string) => {
    if (!confirm("Xóa môn học này?")) return;
    await api(EXAM_API, `/subjects/${id}`, { method: "DELETE" });
    if (selectedSubjectId === id) setSelectedSubjectId("");
    await loadSubjects();
    notifyParent();
  };

  const handleAddChapter = async () => {
    if (!selectedSubjectId || !chapName.trim()) return;
    await api(EXAM_API, `/subjects/${selectedSubjectId}/chapters`, {
      method: "POST",
      body: JSON.stringify({
        name: chapName.trim(),
        order_no: Number(chapOrder) || chapters.length + 1,
      }),
    });
    setChapName("");
    await loadChapters(selectedSubjectId);
    notifyParent();
  };

  const handleDeleteChapter = async (chapId: string) => {
    if (!confirm("Xóa chương này?")) return;
    await api(EXAM_API, `/subjects/chapters/${chapId}`, { method: "DELETE" });
    await loadChapters(selectedSubjectId);
    notifyParent();
  };

  return (
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center bg-slate-950/60 backdrop-blur-xs p-4"
      onClick={onClose}
    >
      <div
        className="flex max-h-[85vh] w-full max-w-3xl flex-col overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-slate-100 bg-gradient-to-r from-indigo-50/80 to-white px-6 py-4">
          <div>
            <h2 className="text-base font-black text-slate-900">Quản lý Môn học & Chương</h2>
            <p className="text-xs text-slate-500">
              Thêm môn học mới và phân chia chương để gắn vào câu hỏi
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

        <div className="grid flex-1 grid-cols-1 gap-4 overflow-y-auto p-6 sm:grid-cols-2">
          {/* CỘT MÔN HỌC */}
          <div className="space-y-3 rounded-2xl border border-slate-200 bg-slate-50/60 p-4">
            <h3 className="text-xs font-black uppercase text-slate-500">1. Danh sách Môn học</h3>
            <div className="flex gap-2">
              <input
                value={subCode}
                onChange={(e) => setSubCode(e.target.value)}
                placeholder="Mã môn"
                className="w-20 rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-xs outline-none focus:border-indigo-500"
              />
              <input
                value={subName}
                onChange={(e) => setSubName(e.target.value)}
                placeholder="Tên môn học..."
                className="flex-1 rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-xs outline-none focus:border-indigo-500"
              />
              <button
                type="button"
                onClick={handleAddSubject}
                className="rounded-xl bg-indigo-600 px-2.5 py-1.5 text-white hover:bg-indigo-700"
                title="Thêm môn học"
              >
                <div>
                  <div className="text-base  text-slate-100">Thêm</div>
                </div>
              </button>
            </div>

            {loading ? (
              <p className="text-xs text-slate-400 py-2">Đang tải...</p>
            ) : subjects.length === 0 ? (
              <p className="text-xs text-slate-400 py-2">Chưa có môn học nào.</p>
            ) : (
              <div className="space-y-1.5 max-h-72 overflow-y-auto pr-1">
                {subjects.map((s) => (
                  <div
                    key={s.subject_id}
                    onClick={() => setSelectedSubjectId(String(s.subject_id))}
                    className={`flex cursor-pointer items-center justify-between rounded-xl border px-3 py-2 text-xs font-bold transition ${
                      selectedSubjectId === String(s.subject_id)
                        ? "border-indigo-500 bg-indigo-50 text-indigo-700"
                        : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    <span className="truncate">
                      [{s.code}] {s.name}
                    </span>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDeleteSubject(String(s.subject_id));
                      }}
                      className="ml-2 shrink-0 text-slate-400 hover:text-rose-600"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* CỘT CHƯƠNG */}
          <div className="space-y-3 rounded-2xl border border-slate-200 bg-slate-50/60 p-4">
            <h3 className="text-xs font-black uppercase text-slate-500">
              2. Chương {selectedSubjectId ? "" : "(Chọn môn học trước)"}
            </h3>

            {selectedSubjectId && (
              <div className="flex gap-2">
                <input
                  type="number"
                  min={1}
                  value={chapOrder}
                  onChange={(e) => setChapOrder(e.target.value)}
                  className="w-14 rounded-xl border border-slate-200 bg-white px-2 py-1.5 text-center text-xs outline-none focus:border-indigo-500"
                  title="Số thứ tự chương"
                />
                <input
                  value={chapName}
                  onChange={(e) => setChapName(e.target.value)}
                  placeholder="Tên chương..."
                  className="flex-1 rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-xs outline-none focus:border-indigo-500"
                />
                <button
                  type="button"
                  onClick={handleAddChapter}
                  className="rounded-xl bg-indigo-600 px-2.5 py-1.5 text-white hover:bg-indigo-700"
                  title="Thêm chương"
                >
                <div>
                  <div className="text-base  text-slate-100">Thêm</div>
                </div>
                </button>
              </div>
            )}

            {chapters.length === 0 ? (
              <p className="text-xs text-slate-400 py-2">
                {selectedSubjectId ? "Môn này chưa có chương nào." : "Hãy chọn 1 môn học ở cột bên trái."}
              </p>
            ) : (
              <div className="space-y-1.5 max-h-72 overflow-y-auto pr-1">
                {chapters.map((c) => (
                  <div
                    key={c.chapter_id}
                    className="flex items-center justify-between rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700"
                  >
                    <span className="truncate">
                      Chương {c.order_no}: {c.name}
                    </span>
                    <button
                      type="button"
                      onClick={() => handleDeleteChapter(String(c.chapter_id))}
                      className="ml-2 shrink-0 text-slate-400 hover:text-rose-600"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="flex justify-end border-t border-slate-100 bg-slate-50 px-6 py-3">
          <button
            type="button"
            onClick={onClose}
            className="rounded-xl bg-slate-900 px-5 py-2 text-xs font-bold text-white hover:bg-slate-800"
          >
            Đóng
          </button>
        </div>
      </div>
    </div>
  );
}