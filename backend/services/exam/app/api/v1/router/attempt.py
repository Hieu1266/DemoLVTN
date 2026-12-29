# # # from datetime import datetime, timedelta, timezone
# # # from typing import List, Dict, Any, Optional
# # # from uuid import UUID
# # # from fastapi import APIRouter, Depends, HTTPException, status
# # # from sqlmodel import Session, select

# # # from app.api.v1.deps import get_db, get_current_user
# # # from app.crud.crud_exam import crud_exam
# # # from app.crud.crud_attempt import crud_attempt
# # # from app.models.attempt import Attempt
# # # from app.models.attempt_answer import AttemptAnswer
# # # from app.models.exam import Exam
# # # from app.models.question import Question
# # # from app.schemas.attempt import (
# # #     JoinExamRequest,
# # #     JoinExamResponse,
# # #     SubmitAttemptRequest,
# # #     AttemptResponse
# # # )

# # # router = APIRouter()


# # # def _get_attr(obj: Any, candidates: List[str], default: Any = None) -> Any:
# # #     if not obj:
# # #         return default
# # #     for attr in candidates:
# # #         if hasattr(obj, attr):
# # #             return getattr(obj, attr)
# # #     return default


# # # def calculate_ends_at(started_at: Optional[datetime], duration_minutes: int) -> Optional[datetime]:
# # #     if started_at and duration_minutes:
# # #         return started_at + timedelta(minutes=duration_minutes)
# # #     return None


# # # def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
# # #     """Ép kiểu datetime về UTC chuẩn xác."""
# # #     if not dt:
# # #         return None
# # #     if dt.tzinfo is None:
# # #         # Nếu DB trả về naive datetime, coi đó là giờ địa phương Server
# # #         local_tz = datetime.now().astimezone().tzinfo
# # #         dt = dt.replace(tzinfo=local_tz)
# # #     return dt.astimezone(timezone.utc)


# # # def _get_max_attempts(exam: Any) -> Optional[int]:
# # #     """Truy xuất an toàn số lần thi tối đa."""
# # #     if not exam:
# # #         return None

# # #     for attr in ["max_attempts", "allowed_attempts", "attempts_limit", "max_attempt"]:
# # #         val = getattr(exam, attr, None)
# # #         if val is not None:
# # #             try:
# # #                 v = int(val)
# # #                 return None if v < 0 else v
# # #             except (ValueError, TypeError):
# # #                 pass

# # #     for dict_attr in ["settings", "data", "config"]:
# # #         config_dict = getattr(exam, dict_attr, None)
# # #         if isinstance(config_dict, dict):
# # #             for key in ["max_attempts", "allowed_attempts", "attempts_limit"]:
# # #                 val = config_dict.get(key)
# # #                 if val is not None:
# # #                     try:
# # #                         v = int(val)
# # #                         return None if v < 0 else v
# # #                     except (ValueError, TypeError):
# # #                         pass

# # #     return None 


# # # # ===================================================================
# # # # 1. THAM GIA THI (RÀNG BUỘC START_AT, END_AT & MAX_ATTEMPTS)
# # # # ===================================================================
# # # @router.post("/join", response_model=JoinExamResponse)
# # # def join_exam(
# # #     req: JoinExamRequest,
# # #     db: Session = Depends(get_db),
# # #     current_user: dict = Depends(get_current_user),
# # # ):
# # #     """Sinh viên nhập mã PIN để tham gia phòng thi (Kèm kiểm tra thời gian mở/đóng đề)."""
# # #     user_id = UUID(current_user["user_id"])
# # #     clean_code = req.access_code.strip() if req.access_code else ""
    
# # #     exam = crud_exam.get_by_access_code(db, access_code=clean_code)
# # #     if not exam:
# # #         statement = select(Exam).where(Exam.access_code.ilike(clean_code))
# # #         exam = db.exec(statement).first()

# # #     if not exam:
# # #         raise HTTPException(
# # #             status_code=404, 
# # #             detail=f"Mã PIN bài thi '{req.access_code}' không hợp lệ hoặc không tồn tại!"
# # #         )

# # #     # 1. KIỂM TRA TRẠNG THÁI ĐỀ THI
# # #     status_str = str(getattr(exam, "status_id", getattr(exam, "status", ""))).upper()
# # #     if status_str not in ["PUBLISHED", "ACTIVE", "READY", ""]:
# # #         raise HTTPException(status_code=400, detail="Đề thi chưa được mở hoặc đã bị đóng!")

# # #     # 2. KIỂM TRA THỜI GIAN MỞ/ĐÓNG ĐỀ THI
# # #     now_utc = datetime.now(timezone.utc)
# # #     start_at_utc = _ensure_utc(getattr(exam, "start_at", None))
# # #     end_at_utc = _ensure_utc(getattr(exam, "end_at", None))

# # #     # Nếu chưa đến giờ mở đề -> Chặn ngay
# # #     if start_at_utc and now_utc < start_at_utc:
# # #         # Chuyển về giờ địa phương để thông báo sinh viên
# # #         start_local = start_at_utc.astimezone().strftime("%H:%M ngày %d/%m/%Y")
# # #         raise HTTPException(
# # #             status_code=400,
# # #             detail=f"Đề thi chưa đến giờ mở! Vui lòng quay lại vào lúc {start_local}."
# # #         )

# # #     # Nếu đã quá giờ đóng đề -> Chặn ngay
# # #     if end_at_utc and now_utc > end_at_utc:
# # #         end_local = end_at_utc.astimezone().strftime("%H:%M ngày %d/%m/%Y")
# # #         raise HTTPException(
# # #             status_code=400,
# # #             detail=f"Phòng thi đã đóng cửa vào lúc {end_local}. Bạn không thể tham gia nữa!"
# # #         )

# # #     # 3. LẤY DANH SÁCH LƯỢT THI CỦA SINH VIÊN
# # #     user_attempts = db.exec(
# # #         select(Attempt).where(
# # #             Attempt.user_id == user_id,
# # #             Attempt.exam_id == exam.exam_id
# # #         ).order_by(Attempt.started_at.asc())
# # #     ).all()

# # #     # Nếu có lượt thi đang làm dang dở (IN_PROGRESS) -> Cho làm tiếp
# # #     active_attempt = next((a for a in user_attempts if a.status == "IN_PROGRESS"), None)
# # #     if active_attempt:
# # #         questions = crud_exam.get_exam_questions(db, exam_id=exam.exam_id)
# # #         resp = JoinExamResponse(
# # #             attempt_id=active_attempt.attempt_id,
# # #             exam_name=exam.exam_name,
# # #             duration_minutes=exam.duration_minutes,
# # #             allow_review_answers=exam.allow_review_answers,
# # #             started_at=active_attempt.started_at,
# # #             ends_at=calculate_ends_at(active_attempt.started_at, exam.duration_minutes),
# # #             saved_answers=_get_attr(active_attempt, ["saved_answers", "draft_answers"], {}) or {},
# # #             questions=questions
# # #         )
# # #         db.close()   # trả kết nối cho PgBouncer ngay, không chờ dependency dọn dẹp
# # #         return resp

# # #     # Đếm các lượt thi đã hoàn thành
# # #     completed_attempts = [a for a in user_attempts if a.status in ["COMPLETED", "NEEDS_GRADING", "SUBMITTED", "FINISHED"]]
# # #     completed_count = len(completed_attempts)

# # #     # 4. KIỂM TRA GIỚI HẠN SỐ LẦN THI (MAX_ATTEMPTS)
# # #     max_attempts = _get_max_attempts(exam)

# # #     if max_attempts is not None and max_attempts > 0:
# # #         if completed_count >= max_attempts:
# # #             raise HTTPException(
# # #                 status_code=400,
# # #                 detail=f"Bạn đã sử dụng hết {completed_count}/{max_attempts} lần làm bài thi cho phép!"
# # #             )

# # #     # 5. Tạo lượt thi mới
# # #     attempt, questions = crud_attempt.create_attempt(db, user_id=user_id, exam=exam)
# # #     resp = JoinExamResponse(
# # #         attempt_id=attempt.attempt_id,
# # #         exam_name=exam.exam_name,
# # #         duration_minutes=exam.duration_minutes,
# # #         allow_review_answers=exam.allow_review_answers,
# # #         started_at=attempt.started_at,
# # #         ends_at=calculate_ends_at(attempt.started_at, exam.duration_minutes),
# # #         saved_answers={},
# # #         questions=questions
# # #     )
# # #     db.close()
# # #     return resp


# # # # ===================================================================
# # # # 2. DANH SÁCH BÀI ĐÃ THI
# # # # ===================================================================
# # # @router.get("/my-results")
# # # @router.get("/my-history")
# # # def get_my_attempts(
# # #     db: Session = Depends(get_db),
# # #     current_user: dict = Depends(get_current_user),
# # # ):
# # #     user_id = UUID(current_user["user_id"])
    
# # #     history_asc = db.exec(
# # #         select(Attempt, Exam)
# # #         .where(Attempt.user_id == user_id)
# # #         .outerjoin(Exam, Attempt.exam_id == Exam.exam_id)
# # #         .order_by(Attempt.started_at.asc())
# # #     ).all()

# # #     exam_counts: Dict[str, int] = {}
# # #     attempt_ordinal: Dict[str, int] = {}

# # #     for attempt, exam in history_asc:
# # #         e_id = str(attempt.exam_id)
# # #         exam_counts[e_id] = exam_counts.get(e_id, 0) + 1
# # #         attempt_ordinal[str(attempt.attempt_id)] = exam_counts[e_id]

# # #     formatted_history = []
# # #     for attempt, exam in reversed(history_asc):
# # #         score_val = _get_attr(attempt, ["score", "total_score", "earned_score"], 0.0)
# # #         max_val = _get_attr(attempt, ["total_points", "max_score", "max_points"], 10.0)
# # #         time_val = _get_attr(attempt, ["completed_at", "submitted_at", "ended_at", "started_at"])
# # #         allow_review = exam.allow_review_answers if exam else True

# # #         e_id = str(attempt.exam_id)
# # #         ord_num = attempt_ordinal.get(str(attempt.attempt_id), 1)
# # #         total_times = exam_counts.get(e_id, 1)

# # #         base_name = exam.exam_name if exam else "Bài thi"
# # #         display_name = f"{base_name} (Lần {ord_num})" if total_times > 1 else base_name

# # #         formatted_history.append({
# # #             "attempt_id": str(attempt.attempt_id),
# # #             "exam_id": e_id,
# # #             "exam_name": display_name,
# # #             "score": float(score_val) if score_val is not None else 0.0,
# # #             "total_score": float(score_val) if score_val is not None else 0.0,
# # #             "total_points": float(max_val) if max_val is not None else 10.0,
# # #             "max_score": float(max_val) if max_val is not None else 10.0,
# # #             "submitted_at": time_val,
# # #             "completed_at": time_val,
# # #             "status": attempt.status,
# # #             "review_allowed": allow_review,
# # #             "allow_review_answers": allow_review
# # #         })

# # #     return formatted_history


# # # # ===================================================================
# # # # 3. CHI TIẾT KẾT QUẢ BÀI THI
# # # # ===================================================================
# # # @router.get("/{attempt_id}/result")
# # # def get_attempt_result(
# # #     attempt_id: UUID,
# # #     db: Session = Depends(get_db),
# # #     current_user: dict = Depends(get_current_user),
# # # ):
# # #     attempt = crud_attempt.get_by_id(db, attempt_id)
# # #     if not attempt:
# # #         raise HTTPException(status_code=404, detail="Không tìm thấy bài làm thi!")

# # #     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
# # #     allow_review = exam.allow_review_answers if exam else True

# # #     answers = db.exec(
# # #         select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt_id)
# # #     ).all()

# # #     questions = db.exec(
# # #         select(Question).where(Question.exam_id == attempt.exam_id)
# # #     ).all()

# # #     ans_map = {a.question_id: a for a in answers}

# # #     detailed_answers = []
# # #     has_pending = False

# # #     for q in questions:
# # #         student_ans = ans_map.get(q.question_id)

# # #         ans_value = None
# # #         earned_pts = 0.0
# # #         is_corr = None

# # #         if student_ans:
# # #             ans_value = (
# # #                 getattr(student_ans, "student_answer", None)
# # #                 or getattr(student_ans, "answer_data", None)
# # #                 or getattr(student_ans, "user_answer", None)
# # #                 or getattr(student_ans, "answer", None)
# # #             )
# # #             earned_pts = getattr(student_ans, "earned_points", getattr(student_ans, "points_earned", 0.0)) or 0.0
# # #             is_corr = getattr(student_ans, "is_correct", None)

# # #         q_type = str(q.question_type or "").lower()

# # #         if q_type in ["essay", "fill_blank", "fill_in_blank", "fill_blank_text", "fill_blank_select"]:
# # #             if is_corr is not True and is_corr is not False:
# # #                 is_corr = None
# # #                 has_pending = True

# # #         q_max_pts = float(q.points) if q.points is not None else 1.0
# # #         q_earned = float(earned_pts) if earned_pts is not None else 0.0

# # #         detailed_answers.append({
# # #             "question_id": str(q.question_id),
# # #             "question_type": q.question_type,
# # #             "content": q.content,
# # #             "options": (q.data or {}).get("options", []),
# # #             "points": q_max_pts,
# # #             "max_points": q_max_pts,
# # #             "student_answer": ans_value,
# # #             "user_answer": ans_value,
# # #             "answer": ans_value,
# # #             "earned_points": q_earned,
# # #             "points_earned": q_earned,
# # #             "score": q_earned,
# # #             "is_correct": is_corr
# # #         })

# # #     score_val = _get_attr(attempt, ["score", "total_score", "earned_score", "final_score"], 0.0)
# # #     total_val = _get_attr(attempt, ["total_points", "max_score", "max_points"], 10.0)
# # #     completed_time = _get_attr(attempt, ["completed_at", "submitted_at", "ended_at", "started_at"])

# # #     status_str = getattr(attempt, "status", "COMPLETED")
# # #     if has_pending or status_str == "NEEDS_GRADING":
# # #         status_str = "NEEDS_GRADING"

# # #     score_num = float(score_val) if score_val is not None else 0.0
# # #     total_num = float(total_val) if total_val is not None else 10.0

# # #     result = {
# # #         "attempt_id": str(attempt.attempt_id),
# # #         "exam_name": exam.exam_name if exam else "Bài thi",
# # #         "score": score_num,
# # #         "total_score": score_num,
# # #         "total_points": total_num,
# # #         "max_score": total_num,
# # #         "status": status_str,
# # #         "completed_at": completed_time,
# # #         "submitted_at": completed_time,
# # #         "allow_review_answers": allow_review,
# # #         "review_allowed": allow_review,
# # #         "answers": detailed_answers if allow_review else None
# # #     }
# # #     db.close()
# # #     return result


# # # @router.get("/{attempt_id}", response_model=JoinExamResponse)
# # # def get_attempt_detail(
# # #     attempt_id: UUID,
# # #     db: Session = Depends(get_db),
# # #     current_user: dict = Depends(get_current_user),
# # # ):
# # #     attempt = crud_attempt.get_by_id(db, attempt_id)
# # #     if not attempt:
# # #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

# # #     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
# # #     questions = crud_exam.get_exam_questions(db, exam_id=attempt.exam_id)
# # #     duration = exam.duration_minutes if exam else 60

# # #     resp = JoinExamResponse(
# # #         attempt_id=attempt.attempt_id,
# # #         exam_name=exam.exam_name if exam else "Bài thi",
# # #         duration_minutes=duration,
# # #         allow_review_answers=exam.allow_review_answers if exam else True,
# # #         started_at=attempt.started_at,
# # #         ends_at=calculate_ends_at(attempt.started_at, duration),
# # #         saved_answers=_get_attr(attempt, ["saved_answers", "draft_answers"], {}) or {},
# # #         questions=questions
# # #     )
# # #     db.close()
# # #     return resp




# # # # @router.put("/{attempt_id}/draft")
# # # # def save_attempt_draft(
# # # #     attempt_id: UUID,
# # # #     payload: Dict[str, Any],
# # # #     db: Session = Depends(get_db),
# # # #     current_user: dict = Depends(get_current_user),
# # # # ):
# # # #     attempt = crud_attempt.get_by_id(db, attempt_id)
# # # #     if not attempt:
# # # #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

# # # #     answers = payload.get("answers", payload)
# # # #     crud_attempt.save_draft(db, attempt=attempt, answers=answers)
# # # #     db.close()
# # # #     return {"status": "success", "message": "Đã lưu nháp thành công"}

# # # @router.put("/{attempt_id}/draft")
# # # def save_attempt_draft(
# # #     attempt_id: UUID,
# # #     payload: Dict[str, Any],
# # #     redis: Redis = Depends(get_redis), # Chèn redis
# # #     current_user: dict = Depends(get_current_user),
# # # ):
# # #     answers = payload.get("answers", payload)
    
# # #     # Ghi thẳng đáp án nháp vào Redis Hash (< 1ms)
# # #     import json
# # #     redis.set(f"exam:draft:{attempt_id}", json.dumps(answers), ex=86400) # Lưu 24h
    
# # #     return {"status": "success", "message": "Đã lưu nháp vào Redis"}



# # # @router.post("/{attempt_id}/submit", response_model=AttemptResponse)
# # # def submit_exam(
# # #     attempt_id: UUID,
# # #     submit_data: SubmitAttemptRequest,
# # #     db: Session = Depends(get_db),
# # #     current_user: dict = Depends(get_current_user),
# # # ):
# # #     user_id = UUID(current_user["user_id"])
# # #     attempt = crud_attempt.get_by_id(db, attempt_id)

# # #     if not attempt:
# # #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt thi!")

# # #     if str(attempt.user_id) != str(user_id):
# # #         raise HTTPException(status_code=403, detail="Bạn không có quyền nộp bài thi này!")

# # #     result = crud_attempt.process_submit(db, attempt=attempt, submit_data=submit_data)
# # #     db.close()
# # #     return result










# # # __________________________________________________
# # import json
# # from datetime import datetime, timedelta, timezone
# # from typing import List, Dict, Any, Optional
# # from uuid import UUID
# # from fastapi import APIRouter, Depends, HTTPException, status
# # from sqlmodel import Session, select
# # from redis import Redis

# # # --- [BỔ SUNG IMPORT get_redis] ---
# # from app.api.v1.deps import get_db, get_current_user, get_redis
# # from app.crud.crud_exam import crud_exam
# # from app.crud.crud_attempt import crud_attempt
# # from app.models.attempt import Attempt
# # from app.models.attempt_answer import AttemptAnswer
# # from app.models.exam import Exam
# # from app.models.question import Question
# # from app.schemas.attempt import (
# #     JoinExamRequest,
# #     JoinExamResponse,
# #     SubmitAttemptRequest,
# #     AttemptResponse
# # )

# # router = APIRouter()


# # def _get_attr(obj: Any, candidates: List[str], default: Any = None) -> Any:
# #     if not obj:
# #         return default
# #     for attr in candidates:
# #         if hasattr(obj, attr):
# #             return getattr(obj, attr)
# #     return default


# # def calculate_ends_at(started_at: Optional[datetime], duration_minutes: int) -> Optional[datetime]:
# #     if started_at and duration_minutes:
# #         return started_at + timedelta(minutes=duration_minutes)
# #     return None


# # def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
# #     """Ép kiểu datetime về UTC chuẩn xác."""
# #     if not dt:
# #         return None
# #     if dt.tzinfo is None:
# #         local_tz = datetime.now().astimezone().tzinfo
# #         dt = dt.replace(tzinfo=local_tz)
# #     return dt.astimezone(timezone.utc)


# # def _get_max_attempts(exam: Any) -> Optional[int]:
# #     """Truy xuất an toàn số lần thi tối đa."""
# #     if not exam:
# #         return None

# #     for attr in ["max_attempts", "allowed_attempts", "attempts_limit", "max_attempt"]:
# #         val = getattr(exam, attr, None)
# #         if val is not None:
# #             try:
# #                 v = int(val)
# #                 return None if v < 0 else v
# #             except (ValueError, TypeError):
# #                 pass

# #     for dict_attr in ["settings", "data", "config"]:
# #         config_dict = getattr(exam, dict_attr, None)
# #         if isinstance(config_dict, dict):
# #             for key in ["max_attempts", "allowed_attempts", "attempts_limit"]:
# #                 val = config_dict.get(key)
# #                 if val is not None:
# #                     try:
# #                         v = int(val)
# #                         return None if v < 0 else v
# #                     except (ValueError, TypeError):
# #                         pass

# #     return None 


# # # ===================================================================
# # # 1. THAM GIA THI (ĐÃ FIX: ĐỌC DRAFT TỪ REDIS KHI VÀO LẠI BÀI)
# # # ===================================================================
# # @router.post("/join", response_model=JoinExamResponse)
# # def join_exam(
# #     req: JoinExamRequest,
# #     db: Session = Depends(get_db),
# #     redis: Redis = Depends(get_redis), # <--- FIX 1: INJECT REDIS
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     """Sinh viên nhập mã PIN để tham gia phòng thi."""
# #     user_id = UUID(current_user["user_id"])
# #     clean_code = req.access_code.strip() if req.access_code else ""
    
# #     exam = crud_exam.get_by_access_code(db, access_code=clean_code)
# #     if not exam:
# #         statement = select(Exam).where(Exam.access_code.ilike(clean_code))
# #         exam = db.exec(statement).first()

# #     if not exam:
# #         raise HTTPException(
# #             status_code=404, 
# #             detail=f"Mã PIN bài thi '{req.access_code}' không hợp lệ hoặc không tồn tại!"
# #         )

# #     # 1. KIỂM TRA TRẠNG THÁI ĐỀ THI
# #     status_str = str(getattr(exam, "status_id", getattr(exam, "status", ""))).upper()
# #     if status_str not in ["PUBLISHED", "ACTIVE", "READY", ""]:
# #         raise HTTPException(status_code=400, detail="Đề thi chưa được mở hoặc đã bị đóng!")

# #     # 2. KIỂM TRA THỜI GIAN MỞ/ĐÓNG ĐỀ THI
# #     now_utc = datetime.now(timezone.utc)
# #     start_at_utc = _ensure_utc(getattr(exam, "start_at", None))
# #     end_at_utc = _ensure_utc(getattr(exam, "end_at", None))

# #     if start_at_utc and now_utc < start_at_utc:
# #         start_local = start_at_utc.astimezone().strftime("%H:%M ngày %d/%m/%Y")
# #         raise HTTPException(
# #             status_code=400,
# #             detail=f"Đề thi chưa đến giờ mở! Vui lòng quay lại vào lúc {start_local}."
# #         )

# #     if end_at_utc and now_utc > end_at_utc:
# #         end_local = end_at_utc.astimezone().strftime("%H:%M ngày %d/%m/%Y")
# #         raise HTTPException(
# #             status_code=400,
# #             detail=f"Phòng thi đã đóng cửa vào lúc {end_local}. Bạn không thể tham gia nữa!"
# #         )

# #     # 3. LẤY DANH SÁCH LƯỢT THI CỦA SINH VIÊN
# #     user_attempts = db.exec(
# #         select(Attempt).where(
# #             Attempt.user_id == user_id,
# #             Attempt.exam_id == exam.exam_id
# #         ).order_by(Attempt.started_at.asc())
# #     ).all()

# #     # Nếu có lượt thi đang làm dang dở (IN_PROGRESS) -> Cho làm tiếp
# #     active_attempt = next((a for a in user_attempts if a.status == "IN_PROGRESS"), None)
# #     if active_attempt:
# #         questions = crud_exam.get_exam_questions(db, exam_id=exam.exam_id)
        
# #         # --- FIX 2: ƯU TIÊN ĐỌC BẢN NHÁP TỪ REDIS RAM ---
# #         # --- SỬA TẠI DÒNG 581 CỦA attempt.py ---
# #         saved_ans = {}
# #         try:
# #             # Thử đọc draft từ Redis RAM
# #             draft_raw = redis.get(f"exam:draft:{active_attempt.attempt_id}")
# #             if draft_raw:
# #                 saved_ans = json.loads(draft_raw)
# #         except Exception as e:
# #             # Nếu Redis rớt kết nối (ConnectionRefused), log lại và fallback về DB
# #             print(f"[WARNING] Không kết nối được Redis ({e}), fallback sang DB.")
# #             saved_ans = {}

# #         # Nếu Redis không có dữ liệu hoặc bị lỗi kết nối -> Lấy từ PostgreSQL
# #         if not saved_ans:
# #             saved_ans = _get_attr(active_attempt, ["saved_answers", "draft_answers"], {}) or {}

# #         resp = JoinExamResponse(
# #             attempt_id=active_attempt.attempt_id,
# #             exam_name=exam.exam_name,
# #             duration_minutes=exam.duration_minutes,
# #             allow_review_answers=exam.allow_review_answers,
# #             started_at=active_attempt.started_at,
# #             ends_at=calculate_ends_at(active_attempt.started_at, exam.duration_minutes),
# #             saved_answers=saved_ans, # <--- Trả bản nháp Redis mới nhất cho UI
# #             questions=questions
# #         )
# #         db.close()
# #         return resp

# #     # Đếm các lượt thi đã hoàn thành
# #     completed_attempts = [a for a in user_attempts if a.status in ["COMPLETED", "NEEDS_GRADING", "SUBMITTED", "FINISHED"]]
# #     completed_count = len(completed_attempts)

# #     # 4. KIỂM TRA GIỚI HẠN SỐ LẦN THI
# #     max_attempts = _get_max_attempts(exam)
# #     if max_attempts is not None and max_attempts > 0:
# #         if completed_count >= max_attempts:
# #             raise HTTPException(
# #                 status_code=400,
# #                 detail=f"Bạn đã sử dụng hết {completed_count}/{max_attempts} lần làm bài thi cho phép!"
# #             )

# #     # 5. Tạo lượt thi mới
# #     attempt, questions = crud_attempt.create_attempt(db, user_id=user_id, exam=exam)
# #     resp = JoinExamResponse(
# #         attempt_id=attempt.attempt_id,
# #         exam_name=exam.exam_name,
# #         duration_minutes=exam.duration_minutes,
# #         allow_review_answers=exam.allow_review_answers,
# #         started_at=attempt.started_at,
# #         ends_at=calculate_ends_at(attempt.started_at, exam.duration_minutes),
# #         saved_answers={},
# #         questions=questions
# #     )
# #     db.close()
# #     return resp


# # # ===================================================================
# # # 2. DANH SÁCH BÀI ĐÃ THI
# # # ===================================================================
# # @router.get("/my-results")
# # @router.get("/my-history")
# # def get_my_attempts(
# #     db: Session = Depends(get_db),
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     user_id = UUID(current_user["user_id"])
    
# #     history_asc = db.exec(
# #         select(Attempt, Exam)
# #         .where(Attempt.user_id == user_id)
# #         .outerjoin(Exam, Attempt.exam_id == Exam.exam_id)
# #         .order_by(Attempt.started_at.asc())
# #     ).all()

# #     exam_counts: Dict[str, int] = {}
# #     attempt_ordinal: Dict[str, int] = {}

# #     for attempt, exam in history_asc:
# #         e_id = str(attempt.exam_id)
# #         exam_counts[e_id] = exam_counts.get(e_id, 0) + 1
# #         attempt_ordinal[str(attempt.attempt_id)] = exam_counts[e_id]

# #     formatted_history = []
# #     for attempt, exam in reversed(history_asc):
# #         score_val = _get_attr(attempt, ["score", "total_score", "earned_score"], 0.0)
# #         max_val = _get_attr(attempt, ["total_points", "max_score", "max_points"], 10.0)
# #         time_val = _get_attr(attempt, ["completed_at", "submitted_at", "ended_at", "started_at"])
# #         allow_review = exam.allow_review_answers if exam else True

# #         e_id = str(attempt.exam_id)
# #         ord_num = attempt_ordinal.get(str(attempt.attempt_id), 1)
# #         total_times = exam_counts.get(e_id, 1)

# #         base_name = exam.exam_name if exam else "Bài thi"
# #         display_name = f"{base_name} (Lần {ord_num})" if total_times > 1 else base_name

# #         formatted_history.append({
# #             "attempt_id": str(attempt.attempt_id),
# #             "exam_id": e_id,
# #             "exam_name": display_name,
# #             "score": float(score_val) if score_val is not None else 0.0,
# #             "total_score": float(score_val) if score_val is not None else 0.0,
# #             "total_points": float(max_val) if max_val is not None else 10.0,
# #             "max_score": float(max_val) if max_val is not None else 10.0,
# #             "submitted_at": time_val,
# #             "completed_at": time_val,
# #             "status": attempt.status,
# #             "review_allowed": allow_review,
# #             "allow_review_answers": allow_review
# #         })

# #     return formatted_history


# # # ===================================================================
# # # 3. CHI TIẾT KẾT QUẢ BÀI THI
# # # ===================================================================
# # @router.get("/{attempt_id}/result")
# # def get_attempt_result(
# #     attempt_id: UUID,
# #     db: Session = Depends(get_db),
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     attempt = crud_attempt.get_by_id(db, attempt_id)
# #     if not attempt:
# #         raise HTTPException(status_code=404, detail="Không tìm thấy bài làm thi!")

# #     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
# #     allow_review = exam.allow_review_answers if exam else True

# #     answers = db.exec(
# #         select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt_id)
# #     ).all()

# #     questions = db.exec(
# #         select(Question).where(Question.exam_id == attempt.exam_id)
# #     ).all()

# #     ans_map = {a.question_id: a for a in answers}

# #     detailed_answers = []
# #     has_pending = False

# #     for q in questions:
# #         student_ans = ans_map.get(q.question_id)

# #         ans_value = None
# #         earned_pts = 0.0
# #         is_corr = None

# #         if student_ans:
# #             ans_value = (
# #                 getattr(student_ans, "student_answer", None)
# #                 or getattr(student_ans, "answer_data", None)
# #                 or getattr(student_ans, "user_answer", None)
# #                 or getattr(student_ans, "answer", None)
# #             )
# #             earned_pts = getattr(student_ans, "earned_points", getattr(student_ans, "points_earned", 0.0)) or 0.0
# #             is_corr = getattr(student_ans, "is_correct", None)

# #         q_type = str(q.question_type or "").lower()

# #         if q_type in ["essay", "fill_blank", "fill_in_blank", "fill_blank_text", "fill_blank_select"]:
# #             if is_corr is not True and is_corr is not False:
# #                 is_corr = None
# #                 has_pending = True

# #         q_max_pts = float(q.points) if q.points is not None else 1.0
# #         q_earned = float(earned_pts) if earned_pts is not None else 0.0

# #         detailed_answers.append({
# #             "question_id": str(q.question_id),
# #             "question_type": q.question_type,
# #             "content": q.content,
# #             "options": (q.data or {}).get("options", []),
# #             "points": q_max_pts,
# #             "max_points": q_max_pts,
# #             "student_answer": ans_value,
# #             "user_answer": ans_value,
# #             "answer": ans_value,
# #             "earned_points": q_earned,
# #             "points_earned": q_earned,
# #             "score": q_earned,
# #             "is_correct": is_corr
# #         })

# #     score_val = _get_attr(attempt, ["score", "total_score", "earned_score", "final_score"], 0.0)
# #     total_val = _get_attr(attempt, ["total_points", "max_score", "max_points"], 10.0)
# #     completed_time = _get_attr(attempt, ["completed_at", "submitted_at", "ended_at", "started_at"])

# #     status_str = getattr(attempt, "status", "COMPLETED")
# #     if has_pending or status_str == "NEEDS_GRADING":
# #         status_str = "NEEDS_GRADING"

# #     score_num = float(score_val) if score_val is not None else 0.0
# #     total_num = float(total_val) if total_val is not None else 10.0

# #     result = {
# #         "attempt_id": str(attempt.attempt_id),
# #         "exam_name": exam.exam_name if exam else "Bài thi",
# #         "score": score_num,
# #         "total_score": score_num,
# #         "total_points": total_num,
# #         "max_score": total_num,
# #         "status": status_str,
# #         "completed_at": completed_time,
# #         "submitted_at": completed_time,
# #         "allow_review_answers": allow_review,
# #         "review_allowed": allow_review,
# #         "answers": detailed_answers if allow_review else None
# #     }
# #     db.close()
# #     return result


# # # ===================================================================
# # # 4. THÔNG TIN CHI TIẾT BÀI THI (ĐÃ FIX: ĐỌC DRAFT TỪ REDIS)
# # # # ===================================================================
# # # @router.get("/{attempt_id}", response_model=JoinExamResponse)
# # # def get_attempt_detail(
# # #     attempt_id: UUID,
# # #     db: Session = Depends(get_db),
# # #     redis: Redis = Depends(get_redis), # <--- FIX 3: INJECT REDIS
# # #     current_user: dict = Depends(get_current_user),
# # # ):
# # #     attempt = crud_attempt.get_by_id(db, attempt_id)
# # #     if not attempt:
# # #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

# # #     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
# # #     questions = crud_exam.get_exam_questions(db, exam_id=attempt.exam_id)
# # #     duration = exam.duration_minutes if exam else 60

# # #     # --- ƯU TIÊN ĐỌC BẢN NHÁP TỪ REDIS RAM ---
# # #     saved_ans = {}
# # #     draft_raw = redis.get(f"exam:draft:{attempt_id}")
# # #     if draft_raw:
# # #         try:
# # #             saved_ans = json.loads(draft_raw)
# # #         except Exception:
# # #             saved_ans = {}
# # #     if not saved_ans:
# # #         saved_ans = _get_attr(attempt, ["saved_answers", "draft_answers"], {}) or {}

# # #     resp = JoinExamResponse(
# # #         attempt_id=attempt.attempt_id,
# # #         exam_name=exam.exam_name if exam else "Bài thi",
# # #         duration_minutes=duration,
# # #         allow_review_answers=exam.allow_review_answers if exam else True,
# # #         started_at=attempt.started_at,
# # #         ends_at=calculate_ends_at(attempt.started_at, duration),
# # #         saved_answers=saved_ans, # <--- Trả bản nháp Redis mới nhất cho UI
# # #         questions=questions
# # #     )
# # #     db.close()
# # #     return resp

# # # --- TẠI DÒNG 817 TRONG attempt.py (HÀM get_attempt_detail) ---
# # @router.get("/{attempt_id}", response_model=JoinExamResponse)
# # def get_attempt_detail(
# #     attempt_id: UUID,
# #     db: Session = Depends(get_db),
# #     redis: Redis = Depends(get_redis),
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     attempt = crud_attempt.get_by_id(db, attempt_id)
# #     if not attempt:
# #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

# #     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
# #     questions = crud_exam.get_exam_questions(db, exam_id=attempt.exam_id)
# #     duration = exam.duration_minutes if exam else 60

# #     # --- BỌC BẪY LỖI AN TOÀN TẠI DÒNG 817 ---
# #     saved_ans = {}
# #     try:
# #         draft_raw = redis.get(f"exam:draft:{attempt_id}")
# #         if draft_raw:
# #             saved_ans = json.loads(draft_raw)
# #     except Exception as e:
# #         # Nếu Redis ngắt kết nối, tự động fallback đọc từ DB
# #         saved_ans = {}

# #     if not saved_ans:
# #         saved_ans = _get_attr(attempt, ["saved_answers", "draft_answers"], {}) or {}

# #     resp = JoinExamResponse(
# #         attempt_id=attempt.attempt_id,
# #         exam_name=exam.exam_name if exam else "Bài thi",
# #         duration_minutes=duration,
# #         allow_review_answers=exam.allow_review_answers if exam else True,
# #         started_at=attempt.started_at,
# #         ends_at=calculate_ends_at(attempt.started_at, duration),
# #         saved_answers=saved_ans,
# #         questions=questions
# #     )
# #     db.close()
# #     return resp





# # # ===================================================================
# # # 5. LƯU BÀI NHÁP (LƯU VÀO REDIS RAM - KHÔNG GHI POSTGRESQL)
# # # ===================================================================
# # @router.put("/{attempt_id}/draft")
# # def save_attempt_draft(
# #     attempt_id: UUID,
# #     payload: Dict[str, Any],
# #     redis: Redis = Depends(get_redis), # Inject redis
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     answers = payload.get("answers", payload)
    
# #     # Ghi thẳng đáp án nháp vào Redis (< 1ms), giải phóng 100% cho Postgres
# #     redis.set(f"exam:draft:{attempt_id}", json.dumps(answers), ex=86400) # Hạn lưu 24h
    
# #     return {"status": "success", "message": "Đã lưu nháp vào Redis"}


# # # ===================================================================
# # # 6. NỘP BÀI THI (ĐÃ FIX: DỌN DẸP REDIS SAU KHÔNG NỘP BÀI)
# # # ===================================================================
# # @router.post("/{attempt_id}/submit", response_model=AttemptResponse)
# # def submit_exam(
# #     attempt_id: UUID,
# #     submit_data: SubmitAttemptRequest,
# #     db: Session = Depends(get_db),
# #     redis: Redis = Depends(get_redis), # <--- FIX 4: INJECT REDIS
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     user_id = UUID(current_user["user_id"])
# #     attempt = crud_attempt.get_by_id(db, attempt_id)

# #     if not attempt:
# #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt thi!")

# #     if str(attempt.user_id) != str(user_id):
# #         raise HTTPException(status_code=403, detail="Bạn không có quyền nộp bài thi này!")

# #     # Chấm điểm & Ghi kết quả chính thức vào PostgreSQL
# #     result = crud_attempt.process_submit(db, attempt=attempt, submit_data=submit_data)

# #     # --- DỌN DẸP KEY NHÁP TÊN REDIS RAM SAU KHỦNG NỘP THÀNH CÔNG ---
# #     try:
# #         redis.delete(f"exam:draft:{attempt_id}")
# #     except Exception:
# #         pass

# #     db.close()
# #     return result



# # code mới
# import json
# from datetime import datetime, timedelta, timezone
# from typing import List, Dict, Any, Optional
# from uuid import UUID
# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlmodel import Session, select
# from redis import Redis

# from app.api.v1.deps import get_db, get_current_user, get_redis
# from app.crud.crud_exam import crud_exam
# from app.crud.crud_attempt import crud_attempt, _sanitize_for_student
# from app.models.attempt import Attempt
# from app.models.attempt_answer import AttemptAnswer
# from app.models.exam import Exam
# from app.schemas.attempt import (
#     JoinExamRequest,
#     JoinExamResponse,
#     SubmitAttemptRequest,
#     AttemptResponse,
#     StudentQuestionView,
# )

# router = APIRouter()

# SUBMIT_GRACE_SECONDS = 15


# def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
#     if not dt:
#         return None
#     if dt.tzinfo is None:
#         return dt.replace(tzinfo=datetime.now().astimezone().tzinfo).astimezone(timezone.utc)
#     return dt.astimezone(timezone.utc)


# def _get_user_id(current_user: dict) -> UUID:
#     uid = current_user.get("user_id") or current_user.get("id") or current_user.get("sub")
#     return UUID(str(uid))


# def _check_attempt_owner(attempt: Attempt, current_user: dict) -> None:
#     role = str(current_user.get("role") or current_user.get("user_role") or "").upper()
#     if role == "ADMIN":
#         return
#     if str(attempt.user_id) != str(_get_user_id(current_user)):
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="Bạn không có quyền truy cập lượt làm bài thi này!",
#         )


# def _is_expired(attempt: Attempt, grace_seconds: int = SUBMIT_GRACE_SECONDS) -> bool:
#     if not attempt.deadline_at:
#         return False
#     deadline_utc = _ensure_utc(attempt.deadline_at)
#     if not deadline_utc:
#         return False
#     return datetime.now(timezone.utc) > deadline_utc + timedelta(seconds=grace_seconds)


# def _get_saved_draft(redis: Redis, attempt: Attempt) -> Dict[str, Any]:
#     """Ưu tiên lấy bản nháp từ Redis, không có mới lấy trong DB."""
#     saved_ans: Dict[str, Any] = {}
#     try:
#         draft_raw = redis.get(f"exam:draft:{attempt.attempt_id}")
#         if draft_raw:
#             saved_ans = json.loads(draft_raw)
#     except Exception:
#         pass
#     if not saved_ans:
#         saved_ans = attempt.draft_answers or {}
#     return saved_ans if isinstance(saved_ans, dict) else {}


# def _auto_submit_expired(db: Session, redis: Redis, attempt_id: UUID) -> Optional[Attempt]:
#     """Khóa dòng Attempt bằng SELECT ... FOR UPDATE, tự chấm theo bản nháp mới nhất rồi đóng bài."""
#     locked_attempt = db.exec(
#         select(Attempt)
#         .where(Attempt.attempt_id == attempt_id)
#         .with_for_update()
#     ).first()

#     if not locked_attempt or locked_attempt.status != "IN_PROGRESS":
#         return locked_attempt

#     draft_ans = _get_saved_draft(redis, locked_attempt)
#     result = crud_attempt.process_submit(
#         db,
#         attempt=locked_attempt,
#         submit_data=SubmitAttemptRequest(answers=draft_ans),
#     )
#     try:
#         redis.delete(f"exam:draft:{attempt_id}")
#     except Exception:
#         pass
#     return result


# def _load_snapshot_questions(db: Session, attempt_id: UUID) -> List[StudentQuestionView]:
#     rows = db.exec(
#         select(AttemptAnswer)
#         .where(AttemptAnswer.attempt_id == attempt_id)
#         .order_by(AttemptAnswer.order_no.asc())
#     ).all()
#     result = []
#     for r in rows:
#         snap = r.snapshot or {}
#         result.append(
#             StudentQuestionView(
#                 question_id=r.question_id,
#                 question_type=snap.get("question_type", "single_choice"),
#                 content=snap.get("content", ""),
#                 data=_sanitize_for_student(snap.get("data")),
#                 points=r.points,
#             )
#         )
#     return result


# @router.post("/join", response_model=JoinExamResponse)
# def join_exam(
#     req: JoinExamRequest,
#     db: Session = Depends(get_db),
#     redis: Redis = Depends(get_redis),
#     current_user: dict = Depends(get_current_user),
# ):
#     user_id = _get_user_id(current_user)
#     exam = crud_exam.get_by_access_code(db, access_code=req.access_code.strip())
#     if not exam:
#         raise HTTPException(status_code=404, detail=f"Mã PIN '{req.access_code}' không tồn tại!")

#     if str(exam.status_id).upper() not in ("PUBLISHED", "ACTIVE", "READY"):
#         raise HTTPException(status_code=400, detail="Đề thi chưa được mở hoặc đã bị đóng!")

#     now_utc = datetime.now(timezone.utc)
#     start_utc = _ensure_utc(exam.start_at)
#     end_utc = _ensure_utc(exam.end_at)
#     if start_utc and now_utc < start_utc:
#         raise HTTPException(status_code=400, detail="Đề thi chưa đến giờ mở!")
#     if end_utc and now_utc > end_utc:
#         raise HTTPException(status_code=400, detail="Phòng thi đã đóng cửa!")

#     user_attempts = db.exec(
#         select(Attempt)
#         .where(Attempt.user_id == user_id, Attempt.exam_id == exam.exam_id)
#         .order_by(Attempt.started_at.asc())
#     ).all()

#     active_attempt = next((a for a in user_attempts if a.status == "IN_PROGRESS"), None)
#     if active_attempt:
#         if _is_expired(active_attempt):
#             closed = _auto_submit_expired(db, redis, active_attempt.attempt_id)
#             if closed:
#                 active_attempt.status = closed.status
#         else:
#             saved_ans = _get_saved_draft(redis, active_attempt)
#             return JoinExamResponse(
#                 attempt_id=active_attempt.attempt_id,
#                 exam_name=exam.exam_name,
#                 duration_minutes=exam.duration_minutes,
#                 allow_review_answers=exam.allow_review_answers,
#                 started_at=active_attempt.started_at,
#                 deadline_at=active_attempt.deadline_at or (active_attempt.started_at + timedelta(minutes=exam.duration_minutes)),
#                 saved_answers=saved_ans,
#                 questions=_load_snapshot_questions(db, active_attempt.attempt_id),
#             )

#     completed_count = len([a for a in user_attempts if a.status in ("COMPLETED", "NEEDS_GRADING")])
#     if exam.max_attempts is not None and int(exam.max_attempts) > 0 and completed_count >= int(exam.max_attempts):
#         raise HTTPException(
#             status_code=400,
#             detail=f"Bạn đã sử dụng hết {completed_count}/{exam.max_attempts} lần làm bài thi!",
#         )

#     attempt, questions = crud_attempt.create_attempt(db, user_id=user_id, exam=exam)
#     return JoinExamResponse(
#         attempt_id=attempt.attempt_id,
#         exam_name=exam.exam_name,
#         duration_minutes=exam.duration_minutes,
#         allow_review_answers=exam.allow_review_answers,
#         started_at=attempt.started_at,
#         deadline_at=attempt.deadline_at,
#         saved_answers={},
#         questions=questions,
#     )


# @router.get("/my-results")
# @router.get("/my-history")
# def get_my_attempts(
#     db: Session = Depends(get_db),
#     redis: Redis = Depends(get_redis),
#     current_user: dict = Depends(get_current_user),
# ):
#     user_id = _get_user_id(current_user)
#     history_asc = db.exec(
#         select(Attempt, Exam)
#         .where(Attempt.user_id == user_id)
#         .outerjoin(Exam, Attempt.exam_id == Exam.exam_id)
#         .order_by(Attempt.started_at.asc())
#     ).all()

#     updated_map: Dict[UUID, Attempt] = {}
#     for att, _ in history_asc:
#         if att.status == "IN_PROGRESS" and _is_expired(att):
#             closed = _auto_submit_expired(db, redis, att.attempt_id)
#             if closed:
#                 updated_map[att.attempt_id] = closed

#     exam_counts: Dict[str, int] = {}
#     attempt_ordinal: Dict[str, int] = {}
#     for att, _ in history_asc:
#         eid = str(att.exam_id)
#         exam_counts[eid] = exam_counts.get(eid, 0) + 1
#         attempt_ordinal[str(att.attempt_id)] = exam_counts[eid]

#     out = []
#     for att, ex in reversed(history_asc):
#         att = updated_map.get(att.attempt_id, att)
#         eid = str(att.exam_id)
#         ord_num = attempt_ordinal[str(att.attempt_id)]
#         base_name = ex.exam_name if ex else "Bài thi"
#         display_name = f"{base_name} (Lần {ord_num})" if exam_counts[eid] > 1 else base_name
#         score_num = float(att.total_score) if att.total_score is not None else 0.0
#         out.append({
#             "attempt_id": str(att.attempt_id),
#             "exam_id": eid,
#             "exam_name": display_name,
#             "score": score_num,
#             "total_score": score_num,
#             "max_score": 10.0,
#             "submitted_at": att.submitted_at or att.started_at,
#             "status": att.status,
#             "allow_review_answers": ex.allow_review_answers if ex else True,
#         })
#     return out


# @router.get("/{attempt_id}/result")
# def get_attempt_result(
#     attempt_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     attempt = crud_attempt.get_by_id(db, attempt_id)
#     if not attempt:
#         raise HTTPException(status_code=404, detail="Không tìm thấy bài làm thi!")

#     _check_attempt_owner(attempt, current_user)

#     if attempt.status == "IN_PROGRESS":
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Bài thi chưa được nộp, không thể xem kết quả!",
#         )

#     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
#     allow_review = exam.allow_review_answers if exam else True

#     ans_rows = db.exec(
#         select(AttemptAnswer)
#         .where(AttemptAnswer.attempt_id == attempt_id)
#         .order_by(AttemptAnswer.order_no.asc())
#     ).all()

#     detailed = []
#     for a in ans_rows:
#         snap = a.snapshot or {}
#         detailed.append({
#             "question_id": str(a.question_id),
#             "question_type": snap.get("question_type", ""),
#             "content": snap.get("content", ""),
#             "data": snap.get("data") or {},
#             "options": (snap.get("data") or {}).get("options", []),
#             "points": float(a.points),
#             "student_answer": a.user_answer,
#             "earned_points": float(a.points_earned or 0.0),
#             "is_correct": a.is_correct,
#         })

#     score_num = float(attempt.total_score) if attempt.total_score is not None else 0.0
#     return {
#         "attempt_id": str(attempt.attempt_id),
#         "exam_name": exam.exam_name if exam else "Bài thi",
#         "score": score_num,
#         "total_score": score_num,
#         "max_score": 10.0,
#         "status": attempt.status,
#         "submitted_at": attempt.submitted_at or attempt.started_at,
#         "allow_review_answers": allow_review,
#         "answers": detailed if allow_review else None,
#     }


# @router.get("/{attempt_id}", response_model=JoinExamResponse)
# def get_attempt_detail(
#     attempt_id: UUID,
#     db: Session = Depends(get_db),
#     redis: Redis = Depends(get_redis),
#     current_user: dict = Depends(get_current_user),
# ):
#     attempt = crud_attempt.get_by_id(db, attempt_id)
#     if not attempt:
#         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

#     _check_attempt_owner(attempt, current_user)

#     if attempt.status == "IN_PROGRESS" and _is_expired(attempt):
#         closed = _auto_submit_expired(db, redis, attempt.attempt_id)
#         if closed:
#             attempt = closed

#     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
#     duration = exam.duration_minutes if exam else 60
#     saved_ans = _get_saved_draft(redis, attempt)

#     return JoinExamResponse(
#         attempt_id=attempt.attempt_id,
#         exam_name=exam.exam_name if exam else "Bài thi",
#         duration_minutes=duration,
#         allow_review_answers=exam.allow_review_answers if exam else True,
#         started_at=attempt.started_at,
#         deadline_at=attempt.deadline_at or (attempt.started_at + timedelta(minutes=duration)),
#         saved_answers=saved_ans,
#         questions=_load_snapshot_questions(db, attempt_id),
#     )


# @router.put("/{attempt_id}/draft")
# def save_attempt_draft(
#     attempt_id: UUID,
#     payload: Dict[str, Any],
#     db: Session = Depends(get_db),
#     redis: Redis = Depends(get_redis),
#     current_user: dict = Depends(get_current_user),
# ):
#     attempt = crud_attempt.get_by_id(db, attempt_id)
#     if not attempt:
#         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

#     _check_attempt_owner(attempt, current_user)
#     if attempt.status != "IN_PROGRESS":
#         raise HTTPException(status_code=400, detail="Bài thi đã kết thúc, không thể lưu nháp!")

#     if _is_expired(attempt):
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Đã hết thời gian làm bài, không thể lưu nháp!",
#         )

#     answers = payload.get("answers", payload)
#     attempt.draft_answers = answers if isinstance(answers, dict) else {}
#     db.add(attempt)
#     db.commit()

#     try:
#         redis.set(f"exam:draft:{attempt_id}", json.dumps(answers), ex=86400)
#         return {"status": "success", "message": "Đã lưu nháp thành công"}
#     except Exception:
#         return {"status": "warning", "message": "Đã lưu nháp vào DB (Redis tạm gián đoạn)"}


# @router.post("/{attempt_id}/submit", response_model=AttemptResponse)
# def submit_exam(
#     attempt_id: UUID,
#     submit_data: SubmitAttemptRequest,
#     db: Session = Depends(get_db),
#     redis: Redis = Depends(get_redis),
#     current_user: dict = Depends(get_current_user),
# ):
#     attempt = crud_attempt.get_by_id(db, attempt_id)
#     if not attempt:
#         raise HTTPException(status_code=404, detail="Không tìm thấy lượt thi!")

#     _check_attempt_owner(attempt, current_user)

#     if attempt.status != "IN_PROGRESS":
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Bài thi đã được nộp trước đó!",
#         )

#     if _is_expired(attempt):
#         return _auto_submit_expired(db, redis, attempt.attempt_id)

#     result = crud_attempt.process_submit(db, attempt=attempt, submit_data=submit_data)
#     try:
#         redis.delete(f"exam:draft:{attempt_id}")
#     except Exception:
#         pass
#     return result











# _______code mới 


# # from datetime import datetime, timedelta, timezone
# # from typing import List, Dict, Any, Optional
# # from uuid import UUID
# # from fastapi import APIRouter, Depends, HTTPException, status
# # from sqlmodel import Session, select

# # from app.api.v1.deps import get_db, get_current_user
# # from app.crud.crud_exam import crud_exam
# # from app.crud.crud_attempt import crud_attempt
# # from app.models.attempt import Attempt
# # from app.models.attempt_answer import AttemptAnswer
# # from app.models.exam import Exam
# # from app.models.question import Question
# # from app.schemas.attempt import (
# #     JoinExamRequest,
# #     JoinExamResponse,
# #     SubmitAttemptRequest,
# #     AttemptResponse
# # )

# # router = APIRouter()


# # def _get_attr(obj: Any, candidates: List[str], default: Any = None) -> Any:
# #     if not obj:
# #         return default
# #     for attr in candidates:
# #         if hasattr(obj, attr):
# #             return getattr(obj, attr)
# #     return default


# # def calculate_ends_at(started_at: Optional[datetime], duration_minutes: int) -> Optional[datetime]:
# #     if started_at and duration_minutes:
# #         return started_at + timedelta(minutes=duration_minutes)
# #     return None


# # def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
# #     """Ép kiểu datetime về UTC chuẩn xác."""
# #     if not dt:
# #         return None
# #     if dt.tzinfo is None:
# #         # Nếu DB trả về naive datetime, coi đó là giờ địa phương Server
# #         local_tz = datetime.now().astimezone().tzinfo
# #         dt = dt.replace(tzinfo=local_tz)
# #     return dt.astimezone(timezone.utc)


# # def _get_max_attempts(exam: Any) -> Optional[int]:
# #     """Truy xuất an toàn số lần thi tối đa."""
# #     if not exam:
# #         return None

# #     for attr in ["max_attempts", "allowed_attempts", "attempts_limit", "max_attempt"]:
# #         val = getattr(exam, attr, None)
# #         if val is not None:
# #             try:
# #                 v = int(val)
# #                 return None if v < 0 else v
# #             except (ValueError, TypeError):
# #                 pass

# #     for dict_attr in ["settings", "data", "config"]:
# #         config_dict = getattr(exam, dict_attr, None)
# #         if isinstance(config_dict, dict):
# #             for key in ["max_attempts", "allowed_attempts", "attempts_limit"]:
# #                 val = config_dict.get(key)
# #                 if val is not None:
# #                     try:
# #                         v = int(val)
# #                         return None if v < 0 else v
# #                     except (ValueError, TypeError):
# #                         pass

# #     return None 


# # # ===================================================================
# # # 1. THAM GIA THI (RÀNG BUỘC START_AT, END_AT & MAX_ATTEMPTS)
# # # ===================================================================
# # @router.post("/join", response_model=JoinExamResponse)
# # def join_exam(
# #     req: JoinExamRequest,
# #     db: Session = Depends(get_db),
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     """Sinh viên nhập mã PIN để tham gia phòng thi (Kèm kiểm tra thời gian mở/đóng đề)."""
# #     user_id = UUID(current_user["user_id"])
# #     clean_code = req.access_code.strip() if req.access_code else ""
    
# #     exam = crud_exam.get_by_access_code(db, access_code=clean_code)
# #     if not exam:
# #         statement = select(Exam).where(Exam.access_code.ilike(clean_code))
# #         exam = db.exec(statement).first()

# #     if not exam:
# #         raise HTTPException(
# #             status_code=404, 
# #             detail=f"Mã PIN bài thi '{req.access_code}' không hợp lệ hoặc không tồn tại!"
# #         )

# #     # 1. KIỂM TRA TRẠNG THÁI ĐỀ THI
# #     status_str = str(getattr(exam, "status_id", getattr(exam, "status", ""))).upper()
# #     if status_str not in ["PUBLISHED", "ACTIVE", "READY", ""]:
# #         raise HTTPException(status_code=400, detail="Đề thi chưa được mở hoặc đã bị đóng!")

# #     # 2. KIỂM TRA THỜI GIAN MỞ/ĐÓNG ĐỀ THI
# #     now_utc = datetime.now(timezone.utc)
# #     start_at_utc = _ensure_utc(getattr(exam, "start_at", None))
# #     end_at_utc = _ensure_utc(getattr(exam, "end_at", None))

# #     # Nếu chưa đến giờ mở đề -> Chặn ngay
# #     if start_at_utc and now_utc < start_at_utc:
# #         # Chuyển về giờ địa phương để thông báo sinh viên
# #         start_local = start_at_utc.astimezone().strftime("%H:%M ngày %d/%m/%Y")
# #         raise HTTPException(
# #             status_code=400,
# #             detail=f"Đề thi chưa đến giờ mở! Vui lòng quay lại vào lúc {start_local}."
# #         )

# #     # Nếu đã quá giờ đóng đề -> Chặn ngay
# #     if end_at_utc and now_utc > end_at_utc:
# #         end_local = end_at_utc.astimezone().strftime("%H:%M ngày %d/%m/%Y")
# #         raise HTTPException(
# #             status_code=400,
# #             detail=f"Phòng thi đã đóng cửa vào lúc {end_local}. Bạn không thể tham gia nữa!"
# #         )

# #     # 3. LẤY DANH SÁCH LƯỢT THI CỦA SINH VIÊN
# #     user_attempts = db.exec(
# #         select(Attempt).where(
# #             Attempt.user_id == user_id,
# #             Attempt.exam_id == exam.exam_id
# #         ).order_by(Attempt.started_at.asc())
# #     ).all()

# #     # Nếu có lượt thi đang làm dang dở (IN_PROGRESS) -> Cho làm tiếp
# #     active_attempt = next((a for a in user_attempts if a.status == "IN_PROGRESS"), None)
# #     if active_attempt:
# #         questions = crud_exam.get_exam_questions(db, exam_id=exam.exam_id)
# #         resp = JoinExamResponse(
# #             attempt_id=active_attempt.attempt_id,
# #             exam_name=exam.exam_name,
# #             duration_minutes=exam.duration_minutes,
# #             allow_review_answers=exam.allow_review_answers,
# #             started_at=active_attempt.started_at,
# #             ends_at=calculate_ends_at(active_attempt.started_at, exam.duration_minutes),
# #             saved_answers=_get_attr(active_attempt, ["saved_answers", "draft_answers"], {}) or {},
# #             questions=questions
# #         )
# #         db.close()   # trả kết nối cho PgBouncer ngay, không chờ dependency dọn dẹp
# #         return resp

# #     # Đếm các lượt thi đã hoàn thành
# #     completed_attempts = [a for a in user_attempts if a.status in ["COMPLETED", "NEEDS_GRADING", "SUBMITTED", "FINISHED"]]
# #     completed_count = len(completed_attempts)

# #     # 4. KIỂM TRA GIỚI HẠN SỐ LẦN THI (MAX_ATTEMPTS)
# #     max_attempts = _get_max_attempts(exam)

# #     if max_attempts is not None and max_attempts > 0:
# #         if completed_count >= max_attempts:
# #             raise HTTPException(
# #                 status_code=400,
# #                 detail=f"Bạn đã sử dụng hết {completed_count}/{max_attempts} lần làm bài thi cho phép!"
# #             )

# #     # 5. Tạo lượt thi mới
# #     attempt, questions = crud_attempt.create_attempt(db, user_id=user_id, exam=exam)
# #     resp = JoinExamResponse(
# #         attempt_id=attempt.attempt_id,
# #         exam_name=exam.exam_name,
# #         duration_minutes=exam.duration_minutes,
# #         allow_review_answers=exam.allow_review_answers,
# #         started_at=attempt.started_at,
# #         ends_at=calculate_ends_at(attempt.started_at, exam.duration_minutes),
# #         saved_answers={},
# #         questions=questions
# #     )
# #     db.close()
# #     return resp


# # # ===================================================================
# # # 2. DANH SÁCH BÀI ĐÃ THI
# # # ===================================================================
# # @router.get("/my-results")
# # @router.get("/my-history")
# # def get_my_attempts(
# #     db: Session = Depends(get_db),
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     user_id = UUID(current_user["user_id"])
    
# #     history_asc = db.exec(
# #         select(Attempt, Exam)
# #         .where(Attempt.user_id == user_id)
# #         .outerjoin(Exam, Attempt.exam_id == Exam.exam_id)
# #         .order_by(Attempt.started_at.asc())
# #     ).all()

# #     exam_counts: Dict[str, int] = {}
# #     attempt_ordinal: Dict[str, int] = {}

# #     for attempt, exam in history_asc:
# #         e_id = str(attempt.exam_id)
# #         exam_counts[e_id] = exam_counts.get(e_id, 0) + 1
# #         attempt_ordinal[str(attempt.attempt_id)] = exam_counts[e_id]

# #     formatted_history = []
# #     for attempt, exam in reversed(history_asc):
# #         score_val = _get_attr(attempt, ["score", "total_score", "earned_score"], 0.0)
# #         max_val = _get_attr(attempt, ["total_points", "max_score", "max_points"], 10.0)
# #         time_val = _get_attr(attempt, ["completed_at", "submitted_at", "ended_at", "started_at"])
# #         allow_review = exam.allow_review_answers if exam else True

# #         e_id = str(attempt.exam_id)
# #         ord_num = attempt_ordinal.get(str(attempt.attempt_id), 1)
# #         total_times = exam_counts.get(e_id, 1)

# #         base_name = exam.exam_name if exam else "Bài thi"
# #         display_name = f"{base_name} (Lần {ord_num})" if total_times > 1 else base_name

# #         formatted_history.append({
# #             "attempt_id": str(attempt.attempt_id),
# #             "exam_id": e_id,
# #             "exam_name": display_name,
# #             "score": float(score_val) if score_val is not None else 0.0,
# #             "total_score": float(score_val) if score_val is not None else 0.0,
# #             "total_points": float(max_val) if max_val is not None else 10.0,
# #             "max_score": float(max_val) if max_val is not None else 10.0,
# #             "submitted_at": time_val,
# #             "completed_at": time_val,
# #             "status": attempt.status,
# #             "review_allowed": allow_review,
# #             "allow_review_answers": allow_review
# #         })

# #     return formatted_history


# # # ===================================================================
# # # 3. CHI TIẾT KẾT QUẢ BÀI THI
# # # ===================================================================
# # @router.get("/{attempt_id}/result")
# # def get_attempt_result(
# #     attempt_id: UUID,
# #     db: Session = Depends(get_db),
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     attempt = crud_attempt.get_by_id(db, attempt_id)
# #     if not attempt:
# #         raise HTTPException(status_code=404, detail="Không tìm thấy bài làm thi!")

# #     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
# #     allow_review = exam.allow_review_answers if exam else True

# #     answers = db.exec(
# #         select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt_id)
# #     ).all()

# #     questions = db.exec(
# #         select(Question).where(Question.exam_id == attempt.exam_id)
# #     ).all()

# #     ans_map = {a.question_id: a for a in answers}

# #     detailed_answers = []
# #     has_pending = False

# #     for q in questions:
# #         student_ans = ans_map.get(q.question_id)

# #         ans_value = None
# #         earned_pts = 0.0
# #         is_corr = None

# #         if student_ans:
# #             ans_value = (
# #                 getattr(student_ans, "student_answer", None)
# #                 or getattr(student_ans, "answer_data", None)
# #                 or getattr(student_ans, "user_answer", None)
# #                 or getattr(student_ans, "answer", None)
# #             )
# #             earned_pts = getattr(student_ans, "earned_points", getattr(student_ans, "points_earned", 0.0)) or 0.0
# #             is_corr = getattr(student_ans, "is_correct", None)

# #         q_type = str(q.question_type or "").lower()

# #         if q_type in ["essay", "fill_blank", "fill_in_blank", "fill_blank_text", "fill_blank_select"]:
# #             if is_corr is not True and is_corr is not False:
# #                 is_corr = None
# #                 has_pending = True

# #         q_max_pts = float(q.points) if q.points is not None else 1.0
# #         q_earned = float(earned_pts) if earned_pts is not None else 0.0

# #         detailed_answers.append({
# #             "question_id": str(q.question_id),
# #             "question_type": q.question_type,
# #             "content": q.content,
# #             "options": (q.data or {}).get("options", []),
# #             "points": q_max_pts,
# #             "max_points": q_max_pts,
# #             "student_answer": ans_value,
# #             "user_answer": ans_value,
# #             "answer": ans_value,
# #             "earned_points": q_earned,
# #             "points_earned": q_earned,
# #             "score": q_earned,
# #             "is_correct": is_corr
# #         })

# #     score_val = _get_attr(attempt, ["score", "total_score", "earned_score", "final_score"], 0.0)
# #     total_val = _get_attr(attempt, ["total_points", "max_score", "max_points"], 10.0)
# #     completed_time = _get_attr(attempt, ["completed_at", "submitted_at", "ended_at", "started_at"])

# #     status_str = getattr(attempt, "status", "COMPLETED")
# #     if has_pending or status_str == "NEEDS_GRADING":
# #         status_str = "NEEDS_GRADING"

# #     score_num = float(score_val) if score_val is not None else 0.0
# #     total_num = float(total_val) if total_val is not None else 10.0

# #     result = {
# #         "attempt_id": str(attempt.attempt_id),
# #         "exam_name": exam.exam_name if exam else "Bài thi",
# #         "score": score_num,
# #         "total_score": score_num,
# #         "total_points": total_num,
# #         "max_score": total_num,
# #         "status": status_str,
# #         "completed_at": completed_time,
# #         "submitted_at": completed_time,
# #         "allow_review_answers": allow_review,
# #         "review_allowed": allow_review,
# #         "answers": detailed_answers if allow_review else None
# #     }
# #     db.close()
# #     return result


# # @router.get("/{attempt_id}", response_model=JoinExamResponse)
# # def get_attempt_detail(
# #     attempt_id: UUID,
# #     db: Session = Depends(get_db),
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     attempt = crud_attempt.get_by_id(db, attempt_id)
# #     if not attempt:
# #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

# #     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
# #     questions = crud_exam.get_exam_questions(db, exam_id=attempt.exam_id)
# #     duration = exam.duration_minutes if exam else 60

# #     resp = JoinExamResponse(
# #         attempt_id=attempt.attempt_id,
# #         exam_name=exam.exam_name if exam else "Bài thi",
# #         duration_minutes=duration,
# #         allow_review_answers=exam.allow_review_answers if exam else True,
# #         started_at=attempt.started_at,
# #         ends_at=calculate_ends_at(attempt.started_at, duration),
# #         saved_answers=_get_attr(attempt, ["saved_answers", "draft_answers"], {}) or {},
# #         questions=questions
# #     )
# #     db.close()
# #     return resp




# # # @router.put("/{attempt_id}/draft")
# # # def save_attempt_draft(
# # #     attempt_id: UUID,
# # #     payload: Dict[str, Any],
# # #     db: Session = Depends(get_db),
# # #     current_user: dict = Depends(get_current_user),
# # # ):
# # #     attempt = crud_attempt.get_by_id(db, attempt_id)
# # #     if not attempt:
# # #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

# # #     answers = payload.get("answers", payload)
# # #     crud_attempt.save_draft(db, attempt=attempt, answers=answers)
# # #     db.close()
# # #     return {"status": "success", "message": "Đã lưu nháp thành công"}

# # @router.put("/{attempt_id}/draft")
# # def save_attempt_draft(
# #     attempt_id: UUID,
# #     payload: Dict[str, Any],
# #     redis: Redis = Depends(get_redis), # Chèn redis
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     answers = payload.get("answers", payload)
    
# #     # Ghi thẳng đáp án nháp vào Redis Hash (< 1ms)
# #     import json
# #     redis.set(f"exam:draft:{attempt_id}", json.dumps(answers), ex=86400) # Lưu 24h
    
# #     return {"status": "success", "message": "Đã lưu nháp vào Redis"}



# # @router.post("/{attempt_id}/submit", response_model=AttemptResponse)
# # def submit_exam(
# #     attempt_id: UUID,
# #     submit_data: SubmitAttemptRequest,
# #     db: Session = Depends(get_db),
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     user_id = UUID(current_user["user_id"])
# #     attempt = crud_attempt.get_by_id(db, attempt_id)

# #     if not attempt:
# #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt thi!")

# #     if str(attempt.user_id) != str(user_id):
# #         raise HTTPException(status_code=403, detail="Bạn không có quyền nộp bài thi này!")

# #     result = crud_attempt.process_submit(db, attempt=attempt, submit_data=submit_data)
# #     db.close()
# #     return result










# # __________________________________________________
# import json
# from datetime import datetime, timedelta, timezone
# from typing import List, Dict, Any, Optional
# from uuid import UUID
# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlmodel import Session, select
# from redis import Redis

# # --- [BỔ SUNG IMPORT get_redis] ---
# from app.api.v1.deps import get_db, get_current_user, get_redis
# from app.crud.crud_exam import crud_exam
# from app.crud.crud_attempt import crud_attempt
# from app.models.attempt import Attempt
# from app.models.attempt_answer import AttemptAnswer
# from app.models.exam import Exam
# from app.models.question import Question
# from app.schemas.attempt import (
#     JoinExamRequest,
#     JoinExamResponse,
#     SubmitAttemptRequest,
#     AttemptResponse
# )

# router = APIRouter()


# def _get_attr(obj: Any, candidates: List[str], default: Any = None) -> Any:
#     if not obj:
#         return default
#     for attr in candidates:
#         if hasattr(obj, attr):
#             return getattr(obj, attr)
#     return default


# def calculate_ends_at(started_at: Optional[datetime], duration_minutes: int) -> Optional[datetime]:
#     if started_at and duration_minutes:
#         return started_at + timedelta(minutes=duration_minutes)
#     return None


# def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
#     """Ép kiểu datetime về UTC chuẩn xác."""
#     if not dt:
#         return None
#     if dt.tzinfo is None:
#         local_tz = datetime.now().astimezone().tzinfo
#         dt = dt.replace(tzinfo=local_tz)
#     return dt.astimezone(timezone.utc)


# def _get_max_attempts(exam: Any) -> Optional[int]:
#     """Truy xuất an toàn số lần thi tối đa."""
#     if not exam:
#         return None

#     for attr in ["max_attempts", "allowed_attempts", "attempts_limit", "max_attempt"]:
#         val = getattr(exam, attr, None)
#         if val is not None:
#             try:
#                 v = int(val)
#                 return None if v < 0 else v
#             except (ValueError, TypeError):
#                 pass

#     for dict_attr in ["settings", "data", "config"]:
#         config_dict = getattr(exam, dict_attr, None)
#         if isinstance(config_dict, dict):
#             for key in ["max_attempts", "allowed_attempts", "attempts_limit"]:
#                 val = config_dict.get(key)
#                 if val is not None:
#                     try:
#                         v = int(val)
#                         return None if v < 0 else v
#                     except (ValueError, TypeError):
#                         pass

#     return None 


# # ===================================================================
# # 1. THAM GIA THI (ĐÃ FIX: ĐỌC DRAFT TỪ REDIS KHI VÀO LẠI BÀI)
# # ===================================================================
# @router.post("/join", response_model=JoinExamResponse)
# def join_exam(
#     req: JoinExamRequest,
#     db: Session = Depends(get_db),
#     redis: Redis = Depends(get_redis), # <--- FIX 1: INJECT REDIS
#     current_user: dict = Depends(get_current_user),
# ):
#     """Sinh viên nhập mã PIN để tham gia phòng thi."""
#     user_id = UUID(current_user["user_id"])
#     clean_code = req.access_code.strip() if req.access_code else ""
    
#     exam = crud_exam.get_by_access_code(db, access_code=clean_code)
#     if not exam:
#         statement = select(Exam).where(Exam.access_code.ilike(clean_code))
#         exam = db.exec(statement).first()

#     if not exam:
#         raise HTTPException(
#             status_code=404, 
#             detail=f"Mã PIN bài thi '{req.access_code}' không hợp lệ hoặc không tồn tại!"
#         )

#     # 1. KIỂM TRA TRẠNG THÁI ĐỀ THI
#     status_str = str(getattr(exam, "status_id", getattr(exam, "status", ""))).upper()
#     if status_str not in ["PUBLISHED", "ACTIVE", "READY", ""]:
#         raise HTTPException(status_code=400, detail="Đề thi chưa được mở hoặc đã bị đóng!")

#     # 2. KIỂM TRA THỜI GIAN MỞ/ĐÓNG ĐỀ THI
#     now_utc = datetime.now(timezone.utc)
#     start_at_utc = _ensure_utc(getattr(exam, "start_at", None))
#     end_at_utc = _ensure_utc(getattr(exam, "end_at", None))

#     if start_at_utc and now_utc < start_at_utc:
#         start_local = start_at_utc.astimezone().strftime("%H:%M ngày %d/%m/%Y")
#         raise HTTPException(
#             status_code=400,
#             detail=f"Đề thi chưa đến giờ mở! Vui lòng quay lại vào lúc {start_local}."
#         )

#     if end_at_utc and now_utc > end_at_utc:
#         end_local = end_at_utc.astimezone().strftime("%H:%M ngày %d/%m/%Y")
#         raise HTTPException(
#             status_code=400,
#             detail=f"Phòng thi đã đóng cửa vào lúc {end_local}. Bạn không thể tham gia nữa!"
#         )

#     # 3. LẤY DANH SÁCH LƯỢT THI CỦA SINH VIÊN
#     user_attempts = db.exec(
#         select(Attempt).where(
#             Attempt.user_id == user_id,
#             Attempt.exam_id == exam.exam_id
#         ).order_by(Attempt.started_at.asc())
#     ).all()

#     # Nếu có lượt thi đang làm dang dở (IN_PROGRESS) -> Cho làm tiếp
#     active_attempt = next((a for a in user_attempts if a.status == "IN_PROGRESS"), None)
#     if active_attempt:
#         questions = crud_exam.get_exam_questions(db, exam_id=exam.exam_id)
        
#         # --- FIX 2: ƯU TIÊN ĐỌC BẢN NHÁP TỪ REDIS RAM ---
#         # --- SỬA TẠI DÒNG 581 CỦA attempt.py ---
#         saved_ans = {}
#         try:
#             # Thử đọc draft từ Redis RAM
#             draft_raw = redis.get(f"exam:draft:{active_attempt.attempt_id}")
#             if draft_raw:
#                 saved_ans = json.loads(draft_raw)
#         except Exception as e:
#             # Nếu Redis rớt kết nối (ConnectionRefused), log lại và fallback về DB
#             print(f"[WARNING] Không kết nối được Redis ({e}), fallback sang DB.")
#             saved_ans = {}

#         # Nếu Redis không có dữ liệu hoặc bị lỗi kết nối -> Lấy từ PostgreSQL
#         if not saved_ans:
#             saved_ans = _get_attr(active_attempt, ["saved_answers", "draft_answers"], {}) or {}

#         resp = JoinExamResponse(
#             attempt_id=active_attempt.attempt_id,
#             exam_name=exam.exam_name,
#             duration_minutes=exam.duration_minutes,
#             allow_review_answers=exam.allow_review_answers,
#             started_at=active_attempt.started_at,
#             ends_at=calculate_ends_at(active_attempt.started_at, exam.duration_minutes),
#             saved_answers=saved_ans, # <--- Trả bản nháp Redis mới nhất cho UI
#             questions=questions
#         )
#         db.close()
#         return resp

#     # Đếm các lượt thi đã hoàn thành
#     completed_attempts = [a for a in user_attempts if a.status in ["COMPLETED", "NEEDS_GRADING", "SUBMITTED", "FINISHED"]]
#     completed_count = len(completed_attempts)

#     # 4. KIỂM TRA GIỚI HẠN SỐ LẦN THI
#     max_attempts = _get_max_attempts(exam)
#     if max_attempts is not None and max_attempts > 0:
#         if completed_count >= max_attempts:
#             raise HTTPException(
#                 status_code=400,
#                 detail=f"Bạn đã sử dụng hết {completed_count}/{max_attempts} lần làm bài thi cho phép!"
#             )

#     # 5. Tạo lượt thi mới
#     attempt, questions = crud_attempt.create_attempt(db, user_id=user_id, exam=exam)
#     resp = JoinExamResponse(
#         attempt_id=attempt.attempt_id,
#         exam_name=exam.exam_name,
#         duration_minutes=exam.duration_minutes,
#         allow_review_answers=exam.allow_review_answers,
#         started_at=attempt.started_at,
#         ends_at=calculate_ends_at(attempt.started_at, exam.duration_minutes),
#         saved_answers={},
#         questions=questions
#     )
#     db.close()
#     return resp


# # ===================================================================
# # 2. DANH SÁCH BÀI ĐÃ THI
# # ===================================================================
# @router.get("/my-results")
# @router.get("/my-history")
# def get_my_attempts(
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     user_id = UUID(current_user["user_id"])
    
#     history_asc = db.exec(
#         select(Attempt, Exam)
#         .where(Attempt.user_id == user_id)
#         .outerjoin(Exam, Attempt.exam_id == Exam.exam_id)
#         .order_by(Attempt.started_at.asc())
#     ).all()

#     exam_counts: Dict[str, int] = {}
#     attempt_ordinal: Dict[str, int] = {}

#     for attempt, exam in history_asc:
#         e_id = str(attempt.exam_id)
#         exam_counts[e_id] = exam_counts.get(e_id, 0) + 1
#         attempt_ordinal[str(attempt.attempt_id)] = exam_counts[e_id]

#     formatted_history = []
#     for attempt, exam in reversed(history_asc):
#         score_val = _get_attr(attempt, ["score", "total_score", "earned_score"], 0.0)
#         max_val = _get_attr(attempt, ["total_points", "max_score", "max_points"], 10.0)
#         time_val = _get_attr(attempt, ["completed_at", "submitted_at", "ended_at", "started_at"])
#         allow_review = exam.allow_review_answers if exam else True

#         e_id = str(attempt.exam_id)
#         ord_num = attempt_ordinal.get(str(attempt.attempt_id), 1)
#         total_times = exam_counts.get(e_id, 1)

#         base_name = exam.exam_name if exam else "Bài thi"
#         display_name = f"{base_name} (Lần {ord_num})" if total_times > 1 else base_name

#         formatted_history.append({
#             "attempt_id": str(attempt.attempt_id),
#             "exam_id": e_id,
#             "exam_name": display_name,
#             "score": float(score_val) if score_val is not None else 0.0,
#             "total_score": float(score_val) if score_val is not None else 0.0,
#             "total_points": float(max_val) if max_val is not None else 10.0,
#             "max_score": float(max_val) if max_val is not None else 10.0,
#             "submitted_at": time_val,
#             "completed_at": time_val,
#             "status": attempt.status,
#             "review_allowed": allow_review,
#             "allow_review_answers": allow_review
#         })

#     return formatted_history


# # ===================================================================
# # 3. CHI TIẾT KẾT QUẢ BÀI THI
# # ===================================================================
# @router.get("/{attempt_id}/result")
# def get_attempt_result(
#     attempt_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     attempt = crud_attempt.get_by_id(db, attempt_id)
#     if not attempt:
#         raise HTTPException(status_code=404, detail="Không tìm thấy bài làm thi!")

#     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
#     allow_review = exam.allow_review_answers if exam else True

#     answers = db.exec(
#         select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt_id)
#     ).all()

#     questions = db.exec(
#         select(Question).where(Question.exam_id == attempt.exam_id)
#     ).all()

#     ans_map = {a.question_id: a for a in answers}

#     detailed_answers = []
#     has_pending = False

#     for q in questions:
#         student_ans = ans_map.get(q.question_id)

#         ans_value = None
#         earned_pts = 0.0
#         is_corr = None

#         if student_ans:
#             ans_value = (
#                 getattr(student_ans, "student_answer", None)
#                 or getattr(student_ans, "answer_data", None)
#                 or getattr(student_ans, "user_answer", None)
#                 or getattr(student_ans, "answer", None)
#             )
#             earned_pts = getattr(student_ans, "earned_points", getattr(student_ans, "points_earned", 0.0)) or 0.0
#             is_corr = getattr(student_ans, "is_correct", None)

#         q_type = str(q.question_type or "").lower()

#         if q_type in ["essay", "fill_blank", "fill_in_blank", "fill_blank_text", "fill_blank_select"]:
#             if is_corr is not True and is_corr is not False:
#                 is_corr = None
#                 has_pending = True

#         q_max_pts = float(q.points) if q.points is not None else 1.0
#         q_earned = float(earned_pts) if earned_pts is not None else 0.0

#         detailed_answers.append({
#             "question_id": str(q.question_id),
#             "question_type": q.question_type,
#             "content": q.content,
#             "options": (q.data or {}).get("options", []),
#             "points": q_max_pts,
#             "max_points": q_max_pts,
#             "student_answer": ans_value,
#             "user_answer": ans_value,
#             "answer": ans_value,
#             "earned_points": q_earned,
#             "points_earned": q_earned,
#             "score": q_earned,
#             "is_correct": is_corr
#         })

#     score_val = _get_attr(attempt, ["score", "total_score", "earned_score", "final_score"], 0.0)
#     total_val = _get_attr(attempt, ["total_points", "max_score", "max_points"], 10.0)
#     completed_time = _get_attr(attempt, ["completed_at", "submitted_at", "ended_at", "started_at"])

#     status_str = getattr(attempt, "status", "COMPLETED")
#     if has_pending or status_str == "NEEDS_GRADING":
#         status_str = "NEEDS_GRADING"

#     score_num = float(score_val) if score_val is not None else 0.0
#     total_num = float(total_val) if total_val is not None else 10.0

#     result = {
#         "attempt_id": str(attempt.attempt_id),
#         "exam_name": exam.exam_name if exam else "Bài thi",
#         "score": score_num,
#         "total_score": score_num,
#         "total_points": total_num,
#         "max_score": total_num,
#         "status": status_str,
#         "completed_at": completed_time,
#         "submitted_at": completed_time,
#         "allow_review_answers": allow_review,
#         "review_allowed": allow_review,
#         "answers": detailed_answers if allow_review else None
#     }
#     db.close()
#     return result


# # ===================================================================
# # 4. THÔNG TIN CHI TIẾT BÀI THI (ĐÃ FIX: ĐỌC DRAFT TỪ REDIS)
# # # ===================================================================
# # @router.get("/{attempt_id}", response_model=JoinExamResponse)
# # def get_attempt_detail(
# #     attempt_id: UUID,
# #     db: Session = Depends(get_db),
# #     redis: Redis = Depends(get_redis), # <--- FIX 3: INJECT REDIS
# #     current_user: dict = Depends(get_current_user),
# # ):
# #     attempt = crud_attempt.get_by_id(db, attempt_id)
# #     if not attempt:
# #         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

# #     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
# #     questions = crud_exam.get_exam_questions(db, exam_id=attempt.exam_id)
# #     duration = exam.duration_minutes if exam else 60

# #     # --- ƯU TIÊN ĐỌC BẢN NHÁP TỪ REDIS RAM ---
# #     saved_ans = {}
# #     draft_raw = redis.get(f"exam:draft:{attempt_id}")
# #     if draft_raw:
# #         try:
# #             saved_ans = json.loads(draft_raw)
# #         except Exception:
# #             saved_ans = {}
# #     if not saved_ans:
# #         saved_ans = _get_attr(attempt, ["saved_answers", "draft_answers"], {}) or {}

# #     resp = JoinExamResponse(
# #         attempt_id=attempt.attempt_id,
# #         exam_name=exam.exam_name if exam else "Bài thi",
# #         duration_minutes=duration,
# #         allow_review_answers=exam.allow_review_answers if exam else True,
# #         started_at=attempt.started_at,
# #         ends_at=calculate_ends_at(attempt.started_at, duration),
# #         saved_answers=saved_ans, # <--- Trả bản nháp Redis mới nhất cho UI
# #         questions=questions
# #     )
# #     db.close()
# #     return resp

# # --- TẠI DÒNG 817 TRONG attempt.py (HÀM get_attempt_detail) ---
# @router.get("/{attempt_id}", response_model=JoinExamResponse)
# def get_attempt_detail(
#     attempt_id: UUID,
#     db: Session = Depends(get_db),
#     redis: Redis = Depends(get_redis),
#     current_user: dict = Depends(get_current_user),
# ):
#     attempt = crud_attempt.get_by_id(db, attempt_id)
#     if not attempt:
#         raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

#     exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
#     questions = crud_exam.get_exam_questions(db, exam_id=attempt.exam_id)
#     duration = exam.duration_minutes if exam else 60

#     # --- BỌC BẪY LỖI AN TOÀN TẠI DÒNG 817 ---
#     saved_ans = {}
#     try:
#         draft_raw = redis.get(f"exam:draft:{attempt_id}")
#         if draft_raw:
#             saved_ans = json.loads(draft_raw)
#     except Exception as e:
#         # Nếu Redis ngắt kết nối, tự động fallback đọc từ DB
#         saved_ans = {}

#     if not saved_ans:
#         saved_ans = _get_attr(attempt, ["saved_answers", "draft_answers"], {}) or {}

#     resp = JoinExamResponse(
#         attempt_id=attempt.attempt_id,
#         exam_name=exam.exam_name if exam else "Bài thi",
#         duration_minutes=duration,
#         allow_review_answers=exam.allow_review_answers if exam else True,
#         started_at=attempt.started_at,
#         ends_at=calculate_ends_at(attempt.started_at, duration),
#         saved_answers=saved_ans,
#         questions=questions
#     )
#     db.close()
#     return resp





# # ===================================================================
# # 5. LƯU BÀI NHÁP (LƯU VÀO REDIS RAM - KHÔNG GHI POSTGRESQL)
# # ===================================================================
# @router.put("/{attempt_id}/draft")
# def save_attempt_draft(
#     attempt_id: UUID,
#     payload: Dict[str, Any],
#     redis: Redis = Depends(get_redis), # Inject redis
#     current_user: dict = Depends(get_current_user),
# ):
#     answers = payload.get("answers", payload)
    
#     # Ghi thẳng đáp án nháp vào Redis (< 1ms), giải phóng 100% cho Postgres
#     redis.set(f"exam:draft:{attempt_id}", json.dumps(answers), ex=86400) # Hạn lưu 24h
    
#     return {"status": "success", "message": "Đã lưu nháp vào Redis"}


# # ===================================================================
# # 6. NỘP BÀI THI (ĐÃ FIX: DỌN DẸP REDIS SAU KHÔNG NỘP BÀI)
# # ===================================================================
# @router.post("/{attempt_id}/submit", response_model=AttemptResponse)
# def submit_exam(
#     attempt_id: UUID,
#     submit_data: SubmitAttemptRequest,
#     db: Session = Depends(get_db),
#     redis: Redis = Depends(get_redis), # <--- FIX 4: INJECT REDIS
#     current_user: dict = Depends(get_current_user),
# ):
#     user_id = UUID(current_user["user_id"])
#     attempt = crud_attempt.get_by_id(db, attempt_id)

#     if not attempt:
#         raise HTTPException(status_code=404, detail="Không tìm thấy lượt thi!")

#     if str(attempt.user_id) != str(user_id):
#         raise HTTPException(status_code=403, detail="Bạn không có quyền nộp bài thi này!")

#     # Chấm điểm & Ghi kết quả chính thức vào PostgreSQL
#     result = crud_attempt.process_submit(db, attempt=attempt, submit_data=submit_data)

#     # --- DỌN DẸP KEY NHÁP TÊN REDIS RAM SAU KHỦNG NỘP THÀNH CÔNG ---
#     try:
#         redis.delete(f"exam:draft:{attempt_id}")
#     except Exception:
#         pass

#     db.close()
#     return result



# code mới
import json
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from app.core import kafka
from sqlmodel import Session, select
from redis import Redis

from app.api.v1.deps import get_db, get_current_user, get_redis
from app.crud.crud_exam import crud_exam
from app.crud.crud_attempt import crud_attempt, _sanitize_for_student
from app.models.attempt import Attempt
from app.models.attempt_answer import AttemptAnswer
from app.models.exam import Exam
from app.schemas.attempt import (
    JoinExamRequest,
    JoinExamResponse,
    SubmitAttemptRequest,
    AttemptResponse,
    StudentQuestionView,
)

router = APIRouter()

SUBMIT_GRACE_SECONDS = 15


def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if not dt:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=datetime.now().astimezone().tzinfo).astimezone(timezone.utc)
    return dt.astimezone(timezone.utc)


def _get_user_id(current_user: dict) -> UUID:
    uid = current_user.get("user_id") or current_user.get("id") or current_user.get("sub")
    return UUID(str(uid))


def _check_attempt_owner(attempt: Attempt, current_user: dict) -> None:
    role = str(current_user.get("role") or current_user.get("user_role") or "").upper()
    if role == "ADMIN":
        return
    if str(attempt.user_id) != str(_get_user_id(current_user)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền truy cập lượt làm bài thi này!",
        )


def _is_expired(attempt: Attempt, grace_seconds: int = SUBMIT_GRACE_SECONDS) -> bool:
    if not attempt.deadline_at:
        return False
    deadline_utc = _ensure_utc(attempt.deadline_at)
    if not deadline_utc:
        return False
    return datetime.now(timezone.utc) > deadline_utc + timedelta(seconds=grace_seconds)


def _get_saved_draft(redis: Redis, attempt: Attempt) -> Dict[str, Any]:
    """Ưu tiên lấy bản nháp từ Redis, không có mới lấy trong DB."""
    saved_ans: Dict[str, Any] = {}
    try:
        draft_raw = redis.get(f"exam:draft:{attempt.attempt_id}")
        if draft_raw:
            saved_ans = json.loads(draft_raw)
    except Exception:
        pass
    if not saved_ans:
        saved_ans = attempt.draft_answers or {}
    return saved_ans if isinstance(saved_ans, dict) else {}


def _auto_submit_expired(db: Session, redis: Redis, attempt_id: UUID) -> Optional[Attempt]:
    """Khóa dòng Attempt bằng SELECT ... FOR UPDATE, tự chấm theo bản nháp mới nhất rồi đóng bài."""
    locked_attempt = db.exec(
        select(Attempt)
        .where(Attempt.attempt_id == attempt_id)
        .with_for_update()
    ).first()

    if not locked_attempt or locked_attempt.status != "IN_PROGRESS":
        return locked_attempt
    # Bai da vao Kafka, dang cho worker cham: khong tu cham bang ban nhap
    try:
        if redis.exists(kafka.pending_key(attempt_id)):
            return locked_attempt
    except Exception:
        pass

    draft_ans = _get_saved_draft(redis, locked_attempt)
    result = crud_attempt.process_submit(
        db,
        attempt=locked_attempt,
        submit_data=SubmitAttemptRequest(answers=draft_ans),
    )
    try:
        redis.delete(f"exam:draft:{attempt_id}")
    except Exception:
        pass
    return result


def _load_snapshot_questions(db: Session, attempt_id: UUID) -> List[StudentQuestionView]:
    rows = db.exec(
        select(AttemptAnswer)
        .where(AttemptAnswer.attempt_id == attempt_id)
        .order_by(AttemptAnswer.order_no.asc())
    ).all()
    result = []
    for r in rows:
        snap = r.snapshot or {}
        result.append(
            StudentQuestionView(
                question_id=r.question_id,
                question_type=snap.get("question_type", "single_choice"),
                content=snap.get("content", ""),
                data=_sanitize_for_student(snap.get("data")),
                points=r.points,
            )
        )
    return result


@router.post("/join", response_model=JoinExamResponse)
def join_exam(
    req: JoinExamRequest,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: dict = Depends(get_current_user),
):
    user_id = _get_user_id(current_user)
    exam = crud_exam.get_by_access_code(db, access_code=req.access_code.strip())
    if not exam:
        raise HTTPException(status_code=404, detail=f"Mã PIN '{req.access_code}' không tồn tại!")

    if str(exam.status_id).upper() not in ("PUBLISHED", "ACTIVE", "READY"):
        raise HTTPException(status_code=400, detail="Đề thi chưa được mở hoặc đã bị đóng!")

    now_utc = datetime.now(timezone.utc)
    start_utc = _ensure_utc(exam.start_at)
    end_utc = _ensure_utc(exam.end_at)
    if start_utc and now_utc < start_utc:
        raise HTTPException(status_code=400, detail="Đề thi chưa đến giờ mở!")
    if end_utc and now_utc > end_utc:
        raise HTTPException(status_code=400, detail="Phòng thi đã đóng cửa!")

    user_attempts = db.exec(
        select(Attempt)
        .where(Attempt.user_id == user_id, Attempt.exam_id == exam.exam_id)
        .order_by(Attempt.started_at.asc())
    ).all()

    active_attempt = next((a for a in user_attempts if a.status == "IN_PROGRESS"), None)
    if active_attempt:
        if _is_expired(active_attempt):
            closed = _auto_submit_expired(db, redis, active_attempt.attempt_id)
            if closed:
                active_attempt.status = closed.status
        else:
            saved_ans = _get_saved_draft(redis, active_attempt)
            return JoinExamResponse(
                attempt_id=active_attempt.attempt_id,
                exam_name=exam.exam_name,
                duration_minutes=exam.duration_minutes,
                allow_review_answers=exam.allow_review_answers,
                started_at=active_attempt.started_at,
                deadline_at=active_attempt.deadline_at or (active_attempt.started_at + timedelta(minutes=exam.duration_minutes)),
                saved_answers=saved_ans,
                questions=_load_snapshot_questions(db, active_attempt.attempt_id),
            )

    completed_count = len([a for a in user_attempts if a.status in ("COMPLETED", "NEEDS_GRADING")])
    if exam.max_attempts is not None and int(exam.max_attempts) > 0 and completed_count >= int(exam.max_attempts):
        raise HTTPException(
            status_code=400,
            detail=f"Bạn đã sử dụng hết {completed_count}/{exam.max_attempts} lần làm bài thi!",
        )

    attempt, questions = crud_attempt.create_attempt(db, user_id=user_id, exam=exam)
    return JoinExamResponse(
        attempt_id=attempt.attempt_id,
        exam_name=exam.exam_name,
        duration_minutes=exam.duration_minutes,
        allow_review_answers=exam.allow_review_answers,
        started_at=attempt.started_at,
        deadline_at=attempt.deadline_at,
        saved_answers={},
        questions=questions,
    )


@router.get("/my-results")
@router.get("/my-history")
def get_my_attempts(
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: dict = Depends(get_current_user),
):
    user_id = _get_user_id(current_user)
    history_asc = db.exec(
        select(Attempt, Exam)
        .where(Attempt.user_id == user_id)
        .outerjoin(Exam, Attempt.exam_id == Exam.exam_id)
        .order_by(Attempt.started_at.asc())
    ).all()

    updated_map: Dict[UUID, Attempt] = {}
    for att, _ in history_asc:
        if att.status == "IN_PROGRESS" and _is_expired(att):
            closed = _auto_submit_expired(db, redis, att.attempt_id)
            if closed:
                updated_map[att.attempt_id] = closed

    exam_counts: Dict[str, int] = {}
    attempt_ordinal: Dict[str, int] = {}
    for att, _ in history_asc:
        eid = str(att.exam_id)
        exam_counts[eid] = exam_counts.get(eid, 0) + 1
        attempt_ordinal[str(att.attempt_id)] = exam_counts[eid]

    out = []
    for att, ex in reversed(history_asc):
        att = updated_map.get(att.attempt_id, att)
        eid = str(att.exam_id)
        ord_num = attempt_ordinal[str(att.attempt_id)]
        base_name = ex.exam_name if ex else "Bài thi"
        display_name = f"{base_name} (Lần {ord_num})" if exam_counts[eid] > 1 else base_name
        score_num = float(att.total_score) if att.total_score is not None else 0.0
        out.append({
            "attempt_id": str(att.attempt_id),
            "exam_id": eid,
            "exam_name": display_name,
            "score": score_num,
            "total_score": score_num,
            "max_score": 10.0,
            "submitted_at": att.submitted_at or att.started_at,
            "status": att.status,
            "allow_review_answers": ex.allow_review_answers if ex else True,
        })
    return out


@router.get("/{attempt_id}/result")
def get_attempt_result(
    attempt_id: UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    attempt = crud_attempt.get_by_id(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài làm thi!")

    _check_attempt_owner(attempt, current_user)

    if attempt.status == "IN_PROGRESS":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bài thi chưa được nộp, không thể xem kết quả!",
        )

    exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
    allow_review = exam.allow_review_answers if exam else True

    ans_rows = db.exec(
        select(AttemptAnswer)
        .where(AttemptAnswer.attempt_id == attempt_id)
        .order_by(AttemptAnswer.order_no.asc())
    ).all()

    detailed = []
    for a in ans_rows:
        snap = a.snapshot or {}
        detailed.append({
            "question_id": str(a.question_id),
            "question_type": snap.get("question_type", ""),
            "content": snap.get("content", ""),
            "data": snap.get("data") or {},
            "options": (snap.get("data") or {}).get("options", []),
            "points": float(a.points),
            "student_answer": a.user_answer,
            "earned_points": float(a.points_earned or 0.0),
            "is_correct": a.is_correct,
        })

    score_num = float(attempt.total_score) if attempt.total_score is not None else 0.0
    return {
        "attempt_id": str(attempt.attempt_id),
        "exam_name": exam.exam_name if exam else "Bài thi",
        "score": score_num,
        "total_score": score_num,
        "max_score": 10.0,
        "status": attempt.status,
        "submitted_at": attempt.submitted_at or attempt.started_at,
        "allow_review_answers": allow_review,
        "answers": detailed if allow_review else None,
    }


@router.get("/{attempt_id}", response_model=JoinExamResponse)
def get_attempt_detail(
    attempt_id: UUID,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: dict = Depends(get_current_user),
):
    attempt = crud_attempt.get_by_id(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

    _check_attempt_owner(attempt, current_user)

    if attempt.status == "IN_PROGRESS" and _is_expired(attempt):
        closed = _auto_submit_expired(db, redis, attempt.attempt_id)
        if closed:
            attempt = closed

    exam = crud_exam.get_by_id(db, exam_id=attempt.exam_id)
    duration = exam.duration_minutes if exam else 60
    saved_ans = _get_saved_draft(redis, attempt)

    return JoinExamResponse(
        attempt_id=attempt.attempt_id,
        exam_name=exam.exam_name if exam else "Bài thi",
        duration_minutes=duration,
        allow_review_answers=exam.allow_review_answers if exam else True,
        started_at=attempt.started_at,
        deadline_at=attempt.deadline_at or (attempt.started_at + timedelta(minutes=duration)),
        saved_answers=saved_ans,
        questions=_load_snapshot_questions(db, attempt_id),
    )


@router.put("/{attempt_id}/draft")
def save_attempt_draft(
    attempt_id: UUID,
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: dict = Depends(get_current_user),
):
    attempt = crud_attempt.get_by_id(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Không tìm thấy lượt làm bài thi!")

    _check_attempt_owner(attempt, current_user)
    if attempt.status != "IN_PROGRESS":
        raise HTTPException(status_code=400, detail="Bài thi đã kết thúc, không thể lưu nháp!")

    if _is_expired(attempt):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Đã hết thời gian làm bài, không thể lưu nháp!",
        )

    answers = payload.get("answers", payload)
    attempt.draft_answers = answers if isinstance(answers, dict) else {}
    db.add(attempt)
    db.commit()

    try:
        redis.set(f"exam:draft:{attempt_id}", json.dumps(answers), ex=86400)
        return {"status": "success", "message": "Đã lưu nháp thành công"}
    except Exception:
        return {"status": "warning", "message": "Đã lưu nháp vào DB (Redis tạm gián đoạn)"}


@router.get("/{attempt_id}/status", response_model=AttemptResponse)
def get_attempt_status(
    attempt_id: UUID,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    attempt = crud_attempt.get_by_id(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Không tìm thấy lượt thi!")
    _check_attempt_owner(attempt, current_user)
    return attempt


@router.post("/{attempt_id}/submit", response_model=AttemptResponse)
def submit_exam(
    attempt_id: UUID,
    submit_data: SubmitAttemptRequest,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
    current_user: dict = Depends(get_current_user),
):
    attempt = crud_attempt.get_by_id(db, attempt_id)
    if not attempt:
        raise HTTPException(status_code=404, detail="Không tìm thấy lượt thi!")

    _check_attempt_owner(attempt, current_user)

    if attempt.status != "IN_PROGRESS":
        return attempt  # nop lai thi tra ket qua cu
    queued = JSONResponse(status_code=202, content={"status": "QUEUED"})
    if kafka.SUBMIT_MODE == "kafka":
        try:
            if redis.exists(kafka.pending_key(attempt_id)) and _is_expired(attempt):
                return queued
        except Exception:
            pass
    if _is_expired(attempt):
        return _auto_submit_expired(db, redis, attempt.attempt_id)

    if kafka.SUBMIT_MODE == "kafka":
        key = kafka.pending_key(attempt_id)
        try:
            redis.set(key, "1", ex=kafka.PENDING_TTL)
        except Exception:
            pass
        try:
            kafka.publish_submit(attempt_id, submit_data.answers)
        except Exception as e:
            print(f"[KAFKA SUBMIT ERROR] {type(e).__name__}: {e}", flush=True)
            try:
                redis.delete(key)
            except Exception:
                pass
            raise HTTPException(
                status_code=503,
                detail="Chưa nhận được bài, vui lòng nộp lại!",
                headers={"Retry-After": "2"},
            )
        return queued
    attempt = db.exec(
        select(Attempt)
        .where(Attempt.attempt_id == attempt_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    ).first()
    if attempt.status != "IN_PROGRESS":
        return attempt
    result = crud_attempt.process_submit(db, attempt=attempt, submit_data=submit_data)
    try:
        redis.delete(f"exam:draft:{attempt_id}")
    except Exception:
        pass
    return result