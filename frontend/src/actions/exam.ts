// // "use client";

// // import { api, EXAM_URL } from "@/src/lib/api";
// // import { QuestionPayload } from "@/src/actions/question";

// // export interface ExamPayload {
// //   exam_name: string;
// //   access_code: string;
// //   duration_minutes: number;
// //   max_attempts?: number | null;
// //   allow_review_answers: boolean;
// //   start_at?: string | null;
// //   end_at?: string | null;
// //   status_id?: string;
// //   question_ids?: string[];
// //   inline_questions?: QuestionPayload[];
// // }

// // export interface Exam {
// //   exam_id: string;
// //   owner_id: string;
// //   exam_name: string;
// //   access_code: string;
// //   duration_minutes: number;
// //   allow_review_answers: boolean;
// //   start_at?: string | null;
// //   end_at?: string | null;
// //   status_id: string;
// //   created_at: string;
// //   updated_at: string;
// // }

// // export interface ExamDetail extends Exam {
// //   questions: Array<{
// //     question_id: string;
// //     question_type: string;
// //     content: string;
// //     data?: Record<string, any>;
// //     points: number;
// //   }>;
// // }

// // export async function getMyExams(search?: string) {
// //   const query = search ? `?search=${encodeURIComponent(search.trim())}` : "";
// //   return await api<Exam[]>(EXAM_URL, `/exams/${query}`, {
// //     method: "GET",
// //   });
// // }

// // export async function createExam(payload: ExamPayload) {
// //   return await api<Exam>(EXAM_URL, "/exams/", {
// //     method: "POST",
// //     body: JSON.stringify(payload),
// //   });
// // }

// // export async function getExamDetail(examId: string) {
// //   return await api<ExamDetail>(EXAM_URL, `/exams/${examId}`, {
// //     method: "GET",
// //   });
// // }

// // export async function updateExam(examId: string, payload: Partial<ExamPayload>) {
// //   return await api<Exam>(EXAM_URL, `/exams/${examId}`, {
// //     method: "PUT",
// //     body: JSON.stringify(payload),
// //   });
// // }

// // export async function deleteExam(examId: string) {
// //   return await api<void>(EXAM_URL, `/exams/${examId}`, {
// //     method: "DELETE",
// //   });
// // }

// // /**
// //  * Sinh viên nhập mã PIN để vào làm bài (Tự động khôi phục lượt thi dở dang nếu reload/văng ra)
// //  */
// // export async function joinExam(accessCode: string) {
// //   return await api<any>(EXAM_URL, "/attempts/join", {
// //     method: "POST",
// //     body: JSON.stringify({ access_code: accessCode }),
// //   });
// // }

// // export async function listMyResults() {
// //   return await api<any>(EXAM_URL, "/attempts/my-results", {
// //     method: "GET",
// //   });
// // }

// // export async function getResult(attemptId: string) {
// //   return await api<any>(EXAM_URL, `/attempts/${attemptId}/result`, {
// //     method: "GET",
// //   });
// // }

// // export async function getAttempt(attemptId: string) {
// //   return await api<any>(EXAM_URL, `/attempts/${attemptId}`, {
// //     method: "GET",
// //   });
// // }

// // /**
// //  * Lưu nháp toàn bộ đáp án khi đang làm bài
// //  */
// // export async function saveDraft(attemptId: string, payload: { answers: Record<string, any> }) {
// //   return await api<any>(EXAM_URL, `/attempts/${attemptId}/draft`, {
// //     method: "PUT",
// //     body: JSON.stringify(payload),
// //   });
// // }

// // /**
// //  * [MỚI] Tự động lưu nháp từng câu hỏi riêng biệt ngay khi sinh viên tick chọn
// //  */
// // export async function saveSingleAnswer(attemptId: string, questionId: string, answerData: any) {
// //   return await api<any>(EXAM_URL, `/attempts/${attemptId}/save-answer`, {
// //     method: "PUT",
// //     body: JSON.stringify({
// //       question_id: questionId,
// //       answer_data: answerData,
// //     }),
// //   });
// // }

// // export async function submitAttempt(attemptId: string, payload: { answers: Record<string, any> }) {
// //   return await api<any>(EXAM_URL, `/attempts/${attemptId}/submit`, {
// //     method: "POST",
// //     body: JSON.stringify(payload),
// //   });
// // }

// // export { createQuestion, deleteQuestion } from "@/src/actions/question";
// // export const getExam = getExamDetail;

// // export async function listQuestions(examId: string) {
// //   const detail = await getExamDetail(examId);
// //   return detail.questions || [];
// // }

// // export async function listSubmissions(
// //   examId: string,
// //   params?: {
// //     page?: number;
// //     pageSize?: number;
// //     status?: string;
// //     search?: string;
// //   }
// // ) {
// //   const queryParams = new URLSearchParams();
// //   if (params?.page) queryParams.set("page", String(params.page));
// //   if (params?.pageSize) queryParams.set("page_size", String(params.pageSize));
// //   if (params?.status && params.status !== "ALL") queryParams.set("status", params.status);
// //   if (params?.search?.trim()) queryParams.set("search", params.search.trim());

// //   const queryString = queryParams.toString() ? `?${queryParams.toString()}` : "";

// //   return await api<any>(EXAM_URL, `/exams/${examId}/submissions${queryString}`, {
// //     method: "GET",
// //   });
// // }

// // export async function getSubmission(attemptId: string) {
// //   return await api<any>(EXAM_URL, `/exams/submissions/${attemptId}`, {
// //     method: "GET",
// //   });
// // }

// // export async function gradeAnswer(attemptId: string, questionId: string, points: number) {
// //   return await api<any>(EXAM_URL, `/exams/submissions/${attemptId}/grade`, {
// //     method: "POST",
// //     body: JSON.stringify({
// //       grades: {
// //         [questionId]: {
// //           earned_points: points,
// //           score: points,
// //           is_correct: points > 0,
// //         },
// //       },
// //       question_id: questionId,
// //       score: points,
// //       points: points,
// //     }),
// //   });
// // }





// // -----------------code Mới-------------------------------







// import { api, EXAM_URL } from "@/src/lib/api";
// import { QuestionPayload } from "@/src/actions/question";
// import type { Chapter, ExamType, MatrixRule, Subject } from "@/src/types/exam";

// export interface ExamPayload {
//   subject_id?: string | null;
//   exam_name: string;
//   exam_type?: ExamType; // "RANDOM_MATRIX" | "FIXED_SET"
//   access_code: string;
//   duration_minutes: number;
//   max_attempts?: number | null;
//   allow_review_answers: boolean;
//   start_at?: string | null;
//   end_at?: string | null;
//   status_id?: string;
//   // Dùng cho Cơ chế 1: Ngẫu nhiên theo ma trận
//   matrix_rules?: MatrixRule[];
//   // Dùng cho Cơ chế 2: Đề khóa chọn sẵn
//   question_ids?: string[];
//   fixed_questions?: Array<{
//     question_id: string;
//     order_no: number;
//     points: number;
//   }>;
//   inline_questions?: QuestionPayload[];
// }

// export interface Exam {
//   exam_id: string;
//   subject_id?: string | null;
//   owner_id: string;
//   exam_name: string;
//   exam_type?: ExamType;
//   access_code: string;
//   duration_minutes: number;
//   max_attempts?: number | null;
//   allow_review_answers: boolean;
//   start_at?: string | null;
//   end_at?: string | null;
//   status_id: string;
//   created_at: string;
//   updated_at: string;
// }

// export interface ExamDetail extends Exam {
//   questions: Array<{
//     question_id: string;
//     question_type: string;
//     content: string;
//     data?: Record<string, any>;
//     points: number;
//     order_no?: number;
//   }>;
//   matrix_rules?: MatrixRule[];
// }

// // ---------- MÔN HỌC & CHƯƠNG (Subject -> Chapter) ----------
// export async function listSubjects() {
//   return await api<Subject[]>(EXAM_URL, "/subjects/", { method: "GET" });
// }

// export async function createSubject(payload: { code: string; name: string }) {
//   return await api<Subject>(EXAM_URL, "/subjects/", {
//     method: "POST",
//     body: JSON.stringify(payload),
//   });
// }

// export async function listChapters(subjectId: string) {
//   return await api<Chapter[]>(EXAM_URL, `/subjects/${subjectId}/chapters`, {
//     method: "GET",
//   });
// }

// export async function createChapter(
//   subjectId: string,
//   payload: { name: string; order_no: number }
// ) {
//   return await api<Chapter>(EXAM_URL, `/subjects/${subjectId}/chapters`, {
//     method: "POST",
//     body: JSON.stringify(payload),
//   });
// }

// // ---------- QUẢN LÝ ĐỀ THI (Exam / Exam_Matrix / exam_question) ----------
// export async function getMyExams(search?: string) {
//   const query = search ? `?search=${encodeURIComponent(search.trim())}` : "";
//   return await api<Exam[]>(EXAM_URL, `/exams/${query}`, {
//     method: "GET",
//   });
// }

// export async function createExam(payload: ExamPayload) {
//   return await api<Exam>(EXAM_URL, "/exams/", {
//     method: "POST",
//     body: JSON.stringify(payload),
//   });
// }

// export async function getExamDetail(examId: string) {
//   return await api<ExamDetail>(EXAM_URL, `/exams/${examId}`, {
//     method: "GET",
//   });
// }

// export async function updateExam(examId: string, payload: Partial<ExamPayload>) {
//   return await api<Exam>(EXAM_URL, `/exams/${examId}`, {
//     method: "PUT",
//     body: JSON.stringify(payload),
//   });
// }

// export async function deleteExam(examId: string) {
//   return await api<void>(EXAM_URL, `/exams/${examId}`, {
//     method: "DELETE",
//   });
// }

// export async function saveExamMatrix(examId: string, rules: MatrixRule[]) {
//   return await api<MatrixRule[]>(EXAM_URL, `/exams/${examId}/matrix`, {
//     method: "PUT",
//     body: JSON.stringify({ matrix_rules: rules }),
//   });
// }

// export async function attachQuestionsToExam(
//   examId: string,
//   items: Array<{ question_id: string; order_no?: number; points?: number }>
// ) {
//   return await api<any>(EXAM_URL, `/exams/${examId}/questions/attach`, {
//     method: "POST",
//     body: JSON.stringify({ items }),
//   });
// }

// // ---------- LƯỢT THI & LÀM BÀI (Attempt / Attempt_Question) ----------
// export async function joinExam(accessCode: string) {
//   return await api<any>(EXAM_URL, "/attempts/join", {
//     method: "POST",
//     body: JSON.stringify({ access_code: accessCode }),
//   });
// }

// export async function listMyResults() {
//   return await api<any>(EXAM_URL, "/attempts/my-results", {
//     method: "GET",
//   });
// }

// export async function getResult(attemptId: string) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}/result`, {
//     method: "GET",
//   });
// }

// export async function getAttempt(attemptId: string) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}`, {
//     method: "GET",
//   });
// }

// export async function saveDraft(attemptId: string, payload: { answers: Record<string, any> }) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}/draft`, {
//     method: "PUT",
//     body: JSON.stringify(payload),
//   });
// }

// export async function saveSingleAnswer(attemptId: string, questionId: string, answerData: any) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}/save-answer`, {
//     method: "PUT",
//     body: JSON.stringify({
//       question_id: questionId,
//       answer_data: answerData,
//     }),
//   });
// }

// export async function submitAttempt(attemptId: string, payload: { answers: Record<string, any> }) {
//   for (let i = 0; ; i++) {
//     try {
//       return await api<any>(EXAM_URL, `/attempts/${attemptId}/submit`, {
//         method: "POST",
//         body: JSON.stringify(payload),
//       });
//     } catch (e: any) {
//       if (i >= 4 || (e.status !== 503 && e.status !== 429)) throw e;
//       await new Promise(r => setTimeout(r, (e.retryAfter + Math.random() * 3) * 1000));
//     }
//   }
// }

// export { createQuestion, deleteQuestion } from "@/src/actions/question";
// export const getExam = getExamDetail;

// export async function listQuestions(examId: string) {
//   const detail = await getExamDetail(examId);
//   return detail.questions || [];
// }

// // ---------- CHẤM BÀI (Submission / Attempt_Answer) ----------
// export async function listSubmissions(
//   examId: string,
//   params?: {
//     page?: number;
//     pageSize?: number;
//     status?: string;
//     search?: string;
//   }
// ) {
//   const queryParams = new URLSearchParams();
//   if (params?.page) queryParams.set("page", String(params.page));
//   if (params?.pageSize) queryParams.set("page_size", String(params.pageSize));
//   if (params?.status && params.status !== "ALL") queryParams.set("status", params.status);
//   if (params?.search?.trim()) queryParams.set("search", params.search.trim());

//   const queryString = queryParams.toString() ? `?${queryParams.toString()}` : "";

//   return await api<any>(EXAM_URL, `/exams/${examId}/submissions${queryString}`, {
//     method: "GET",
//   });
// }

// export async function getSubmission(attemptId: string) {
//   return await api<any>(EXAM_URL, `/exams/submissions/${attemptId}`, {
//     method: "GET",
//   });
// }

// export async function gradeAnswer(attemptId: string, questionId: string, points: number) {
//   return await api<any>(EXAM_URL, `/exams/submissions/${attemptId}/grade`, {
//     method: "POST",
//     body: JSON.stringify({
//       grades: {
//         [questionId]: {
//           earned_points: points,
//           score: points,
//           is_correct: points > 0,
//         },
//       },
//       question_id: questionId,
//       score: points,
//       points: points,
//     }),
//   });
// }



// code mới



// "use client";

// import { api, EXAM_URL } from "@/src/lib/api";
// import { QuestionPayload } from "@/src/actions/question";

// export interface ExamPayload {
//   exam_name: string;
//   access_code: string;
//   duration_minutes: number;
//   max_attempts?: number | null;
//   allow_review_answers: boolean;
//   start_at?: string | null;
//   end_at?: string | null;
//   status_id?: string;
//   question_ids?: string[];
//   inline_questions?: QuestionPayload[];
// }

// export interface Exam {
//   exam_id: string;
//   owner_id: string;
//   exam_name: string;
//   access_code: string;
//   duration_minutes: number;
//   allow_review_answers: boolean;
//   start_at?: string | null;
//   end_at?: string | null;
//   status_id: string;
//   created_at: string;
//   updated_at: string;
// }

// export interface ExamDetail extends Exam {
//   questions: Array<{
//     question_id: string;
//     question_type: string;
//     content: string;
//     data?: Record<string, any>;
//     points: number;
//   }>;
// }

// export async function getMyExams(search?: string) {
//   const query = search ? `?search=${encodeURIComponent(search.trim())}` : "";
//   return await api<Exam[]>(EXAM_URL, `/exams/${query}`, {
//     method: "GET",
//   });
// }

// export async function createExam(payload: ExamPayload) {
//   return await api<Exam>(EXAM_URL, "/exams/", {
//     method: "POST",
//     body: JSON.stringify(payload),
//   });
// }

// export async function getExamDetail(examId: string) {
//   return await api<ExamDetail>(EXAM_URL, `/exams/${examId}`, {
//     method: "GET",
//   });
// }

// export async function updateExam(examId: string, payload: Partial<ExamPayload>) {
//   return await api<Exam>(EXAM_URL, `/exams/${examId}`, {
//     method: "PUT",
//     body: JSON.stringify(payload),
//   });
// }

// export async function deleteExam(examId: string) {
//   return await api<void>(EXAM_URL, `/exams/${examId}`, {
//     method: "DELETE",
//   });
// }

// /**
//  * Sinh viên nhập mã PIN để vào làm bài (Tự động khôi phục lượt thi dở dang nếu reload/văng ra)
//  */
// export async function joinExam(accessCode: string) {
//   return await api<any>(EXAM_URL, "/attempts/join", {
//     method: "POST",
//     body: JSON.stringify({ access_code: accessCode }),
//   });
// }

// export async function listMyResults() {
//   return await api<any>(EXAM_URL, "/attempts/my-results", {
//     method: "GET",
//   });
// }

// export async function getResult(attemptId: string) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}/result`, {
//     method: "GET",
//   });
// }

// export async function getAttempt(attemptId: string) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}`, {
//     method: "GET",
//   });
// }

// /**
//  * Lưu nháp toàn bộ đáp án khi đang làm bài
//  */
// export async function saveDraft(attemptId: string, payload: { answers: Record<string, any> }) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}/draft`, {
//     method: "PUT",
//     body: JSON.stringify(payload),
//   });
// }

// /**
//  * [MỚI] Tự động lưu nháp từng câu hỏi riêng biệt ngay khi sinh viên tick chọn
//  */
// export async function saveSingleAnswer(attemptId: string, questionId: string, answerData: any) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}/save-answer`, {
//     method: "PUT",
//     body: JSON.stringify({
//       question_id: questionId,
//       answer_data: answerData,
//     }),
//   });
// }

// export async function submitAttempt(attemptId: string, payload: { answers: Record<string, any> }) {
//   return await api<any>(EXAM_URL, `/attempts/${attemptId}/submit`, {
//     method: "POST",
//     body: JSON.stringify(payload),
//   });
// }

// export { createQuestion, deleteQuestion } from "@/src/actions/question";
// export const getExam = getExamDetail;

// export async function listQuestions(examId: string) {
//   const detail = await getExamDetail(examId);
//   return detail.questions || [];
// }

// export async function listSubmissions(
//   examId: string,
//   params?: {
//     page?: number;
//     pageSize?: number;
//     status?: string;
//     search?: string;
//   }
// ) {
//   const queryParams = new URLSearchParams();
//   if (params?.page) queryParams.set("page", String(params.page));
//   if (params?.pageSize) queryParams.set("page_size", String(params.pageSize));
//   if (params?.status && params.status !== "ALL") queryParams.set("status", params.status);
//   if (params?.search?.trim()) queryParams.set("search", params.search.trim());

//   const queryString = queryParams.toString() ? `?${queryParams.toString()}` : "";

//   return await api<any>(EXAM_URL, `/exams/${examId}/submissions${queryString}`, {
//     method: "GET",
//   });
// }

// export async function getSubmission(attemptId: string) {
//   return await api<any>(EXAM_URL, `/exams/submissions/${attemptId}`, {
//     method: "GET",
//   });
// }

// export async function gradeAnswer(attemptId: string, questionId: string, points: number) {
//   return await api<any>(EXAM_URL, `/exams/submissions/${attemptId}/grade`, {
//     method: "POST",
//     body: JSON.stringify({
//       grades: {
//         [questionId]: {
//           earned_points: points,
//           score: points,
//           is_correct: points > 0,
//         },
//       },
//       question_id: questionId,
//       score: points,
//       points: points,
//     }),
//   });
// }





// -----------------code Mới-------------------------------







import { api, EXAM_URL } from "@/src/lib/api";
import { QuestionPayload } from "@/src/actions/question";
import type { Chapter, ExamType, MatrixRule, Subject } from "@/src/types/exam";

export interface ExamPayload {
  subject_id?: string | null;
  exam_name: string;
  exam_type?: ExamType; // "RANDOM_MATRIX" | "FIXED_SET"
  access_code: string;
  duration_minutes: number;
  max_attempts?: number | null;
  allow_review_answers: boolean;
  start_at?: string | null;
  end_at?: string | null;
  status_id?: string;
  // Dùng cho Cơ chế 1: Ngẫu nhiên theo ma trận
  matrix_rules?: MatrixRule[];
  // Dùng cho Cơ chế 2: Đề khóa chọn sẵn
  question_ids?: string[];
  fixed_questions?: Array<{
    question_id: string;
    order_no: number;
    points: number;
  }>;
  inline_questions?: QuestionPayload[];
}

export interface Exam {
  exam_id: string;
  subject_id?: string | null;
  owner_id: string;
  exam_name: string;
  exam_type?: ExamType;
  access_code: string;
  duration_minutes: number;
  max_attempts?: number | null;
  allow_review_answers: boolean;
  start_at?: string | null;
  end_at?: string | null;
  status_id: string;
  created_at: string;
  updated_at: string;
}

export interface ExamDetail extends Exam {
  questions: Array<{
    question_id: string;
    question_type: string;
    content: string;
    data?: Record<string, any>;
    points: number;
    order_no?: number;
  }>;
  matrix_rules?: MatrixRule[];
}

// ---------- MÔN HỌC & CHƯƠNG (Subject -> Chapter) ----------
export async function listSubjects() {
  return await api<Subject[]>(EXAM_URL, "/subjects/", { method: "GET" });
}

export async function createSubject(payload: { code: string; name: string }) {
  return await api<Subject>(EXAM_URL, "/subjects/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listChapters(subjectId: string) {
  return await api<Chapter[]>(EXAM_URL, `/subjects/${subjectId}/chapters`, {
    method: "GET",
  });
}

export async function createChapter(
  subjectId: string,
  payload: { name: string; order_no: number }
) {
  return await api<Chapter>(EXAM_URL, `/subjects/${subjectId}/chapters`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

// ---------- QUẢN LÝ ĐỀ THI (Exam / Exam_Matrix / exam_question) ----------
export async function getMyExams(search?: string) {
  const query = search ? `?search=${encodeURIComponent(search.trim())}` : "";
  return await api<Exam[]>(EXAM_URL, `/exams/${query}`, {
    method: "GET",
  });
}

export async function createExam(payload: ExamPayload) {
  return await api<Exam>(EXAM_URL, "/exams/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function getExamDetail(examId: string) {
  return await api<ExamDetail>(EXAM_URL, `/exams/${examId}`, {
    method: "GET",
  });
}

export async function updateExam(examId: string, payload: Partial<ExamPayload>) {
  return await api<Exam>(EXAM_URL, `/exams/${examId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export async function deleteExam(examId: string) {
  return await api<void>(EXAM_URL, `/exams/${examId}`, {
    method: "DELETE",
  });
}

export async function saveExamMatrix(examId: string, rules: MatrixRule[]) {
  return await api<MatrixRule[]>(EXAM_URL, `/exams/${examId}/matrix`, {
    method: "PUT",
    body: JSON.stringify({ matrix_rules: rules }),
  });
}

export async function attachQuestionsToExam(
  examId: string,
  items: Array<{ question_id: string; order_no?: number; points?: number }>
) {
  return await api<any>(EXAM_URL, `/exams/${examId}/questions/attach`, {
    method: "POST",
    body: JSON.stringify({ items }),
  });
}

// ---------- LƯỢT THI & LÀM BÀI (Attempt / Attempt_Question) ----------
export async function joinExam(accessCode: string) {
  return await api<any>(EXAM_URL, "/attempts/join", {
    method: "POST",
    body: JSON.stringify({ access_code: accessCode }),
  });
}

export async function listMyResults() {
  return await api<any>(EXAM_URL, "/attempts/my-results", {
    method: "GET",
  });
}

export async function getResult(attemptId: string) {
  return await api<any>(EXAM_URL, `/attempts/${attemptId}/result`, {
    method: "GET",
  });
}

export async function getAttempt(attemptId: string) {
  return await api<any>(EXAM_URL, `/attempts/${attemptId}`, {
    method: "GET",
  });
}

export async function saveDraft(attemptId: string, payload: { answers: Record<string, any> }) {
  return await api<any>(EXAM_URL, `/attempts/${attemptId}/draft`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export async function saveSingleAnswer(attemptId: string, questionId: string, answerData: any) {
  return await api<any>(EXAM_URL, `/attempts/${attemptId}/save-answer`, {
    method: "PUT",
    body: JSON.stringify({
      question_id: questionId,
      answer_data: answerData,
    }),
  });
}

export async function submitAttempt(attemptId: string, payload: { answers: Record<string, any> }) {
  const sleep = (ms: number) => new Promise(r => setTimeout(r, ms));
  let res: any;
  for (let i = 0; ; i++) {
    try {
      res = await api<any>(EXAM_URL, `/attempts/${attemptId}/submit`, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      break;
    } catch (e: any) {
      if (i >= 4 || (e.status !== 503 && e.status !== 429)) throw e;
      await sleep(((e.retryAfter ?? 2) + Math.random() * 3) * 1000);
    }
  }
  if (res?.status !== "QUEUED") return res;

  // Chờ worker chấm
  for (let i = 0; i < 40; i++) {
    await sleep(1500 + Math.random() * 1000);
    try {
      const attempt = await api<any>(EXAM_URL, `/attempts/${attemptId}/status`);
      if (attempt.status !== "IN_PROGRESS") return attempt;
    } catch {
      // gateway đang bận, hỏi lại sau
    }
  }
  throw new Error("Bài đã được nhận và đang chờ chấm. Xem lại kết quả sau ít phút.");
}

export { createQuestion, deleteQuestion } from "@/src/actions/question";
export const getExam = getExamDetail;

export async function listQuestions(examId: string) {
  const detail = await getExamDetail(examId);
  return detail.questions || [];
}

// ---------- CHẤM BÀI (Submission / Attempt_Answer) ----------
export async function listSubmissions(
  examId: string,
  params?: {
    page?: number;
    pageSize?: number;
    status?: string;
    search?: string;
  }
) {
  const queryParams = new URLSearchParams();
  if (params?.page) queryParams.set("page", String(params.page));
  if (params?.pageSize) queryParams.set("page_size", String(params.pageSize));
  if (params?.status && params.status !== "ALL") queryParams.set("status", params.status);
  if (params?.search?.trim()) queryParams.set("search", params.search.trim());

  const queryString = queryParams.toString() ? `?${queryParams.toString()}` : "";

  return await api<any>(EXAM_URL, `/exams/${examId}/submissions${queryString}`, {
    method: "GET",
  });
}

export async function getSubmission(attemptId: string) {
  return await api<any>(EXAM_URL, `/exams/submissions/${attemptId}`, {
    method: "GET",
  });
}

export async function gradeAnswer(attemptId: string, questionId: string, points: number) {
  return await api<any>(EXAM_URL, `/exams/submissions/${attemptId}/grade`, {
    method: "POST",
    body: JSON.stringify({
      grades: {
        [questionId]: {
          earned_points: points,
          score: points,
          is_correct: points > 0,
        },
      },
      question_id: questionId,
      score: points,
      points: points,
    }),
  });
}