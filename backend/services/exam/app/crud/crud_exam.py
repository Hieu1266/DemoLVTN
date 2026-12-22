# from datetime import datetime, timezone
# from typing import List, Optional, Dict, Any
# from uuid import UUID
# from sqlmodel import Session, select
# from app.models.exam import Exam
# from app.models.question import Question


# from datetime import datetime, timezone

# def parse_dt(value: Any) -> Optional[datetime]:
#     """
#     Đổi chuỗi ISO thành datetime UTC chuẩn.
#     Nếu chuỗi không chứa múi giờ (naive), tự động gán múi giờ địa phương (UTC+7)
#     trước khi đổi sang UTC để tránh lệch 7 tiếng.
#     """
#     if value is None or value == "":
#         return None
        
#     if isinstance(value, datetime):
#         dt = value
#     else:
#         val_str = str(value).strip()
#         if val_str.endswith("Z"):
#             val_str = val_str[:-1] + "+00:00"
#         dt = datetime.fromisoformat(val_str)

#     # 🔴 SỬA LỖI: Nếu chuỗi gửi từ Frontend chưa có Múi giờ, coi đó là giờ Local (Việt Nam UTC+7)
#     if dt.tzinfo is None:
#         local_tz = datetime.now().astimezone().tzinfo
#         dt = dt.replace(tzinfo=local_tz)

#     # Đưa về UTC chuẩn để lưu trữ DB và so sánh nhất quán
#     return dt.astimezone(timezone.utc)


# def _set_model_field(obj: Any, candidates: List[str], value: Any) -> Optional[str]:
#     """Gán giá trị an toàn vào field tồn tại trong SQLModel."""
#     fields = getattr(obj, "model_fields", {})
#     for field in candidates:
#         if field in fields or hasattr(obj, field):
#             setattr(obj, field, value)
#             return field
#     return None


# class CRUDExam:
#     def get_by_id(self, db: Session, exam_id: UUID) -> Optional[Exam]:
#         return db.get(Exam, exam_id)


#     def get_instructor_exams(self, db: Session, instructor_id: UUID) -> List[Exam]:
#         """Lấy danh sách đề thi do chính Giảng viên đó tạo ra."""
#         from sqlmodel import or_
        
#         conds = []
#         if hasattr(Exam, "created_by"):
#             conds.append(Exam.created_by == instructor_id)
#         if hasattr(Exam, "owner_id"):
#             conds.append(Exam.owner_id == instructor_id)
#         if hasattr(Exam, "user_id"):
#             conds.append(Exam.user_id == instructor_id)

#         statement = select(Exam)
#         if conds:
#             statement = statement.where(or_(*conds))
            
#         if hasattr(Exam, "created_at"):
#             statement = statement.order_by(Exam.created_at.desc())
            
#         return db.exec(statement).all()


#     def get_by_access_code(self, db: Session, access_code: str) -> Optional[Exam]:
#         clean_code = access_code.strip() if access_code else ""
#         statement = select(Exam).where(Exam.access_code.ilike(clean_code))
#         return db.exec(statement).first()

#     def get_exam_questions(self, db: Session, exam_id: UUID) -> List[Question]:
#         statement = select(Question).where(Question.exam_id == exam_id)
#         return db.exec(statement).all()

#     def create_exam(self, db: Session, payload: Any, owner_id: Optional[UUID] = None) -> Exam:
#         """Tạo đề thi mới, gắn owner_id cho bài thi và toàn bộ câu hỏi được clone/tạo mới."""
#         data = payload.model_dump() if hasattr(payload, "model_dump") else (payload if isinstance(payload, dict) else {})

#         final_owner_id = owner_id or data.get("owner_id") or data.get("user_id")
#         if isinstance(final_owner_id, str):
#             final_owner_id = UUID(final_owner_id)

#         # 1. Khởi tạo đối tượng Exam
#         db_exam = Exam(
#             exam_name=data.get("exam_name"),
#             access_code=str(data.get("access_code", "")).upper().strip(),
#             duration_minutes=int(data.get("duration_minutes", 60)),
#             allow_review_answers=bool(data.get("allow_review_answers", True)),
#             status_id=str(data.get("status_id", "DRAFT"))
#         )

#         _set_model_field(db_exam, ["owner_id", "user_id", "created_by"], final_owner_id)
#         _set_model_field(db_exam, ["start_at", "started_at", "opening_at"], parse_dt(data.get("start_at")))
#         _set_model_field(db_exam, ["end_at", "ended_at", "closing_at"], parse_dt(data.get("end_at")))
#         _set_model_field(db_exam, ["max_attempts", "allowed_attempts", "attempts_limit"], data.get("max_attempts"))

#         db.add(db_exam)
#         db.commit()
#         db.refresh(db_exam)

#         # 2. XỬ LÝ CÂU HỎI NGÂN HÀNG: CLONE CÂU HỎI KÈM OWNER_ID
#         question_ids = data.get("question_ids", [])
#         for q_id in question_ids:
#             try:
#                 q_uuid = UUID(str(q_id))
#                 bank_q = db.get(Question, q_uuid)
#                 if bank_q:
#                     # Lấy owner_id từ câu hỏi gốc hoặc lấy owner_id của bài thi
#                     q_owner = getattr(bank_q, "owner_id", None) or final_owner_id

#                     cloned_q = Question(
#                         exam_id=db_exam.exam_id,
#                         question_type=bank_q.question_type,
#                         content=bank_q.content,
#                         points=bank_q.points,
#                         data=bank_q.data
#                     )
#                     _set_model_field(cloned_q, ["owner_id", "user_id", "created_by"], q_owner)
#                     db.add(cloned_q)
#             except (ValueError, TypeError):
#                 continue

#         # 3. XỬ LÝ CÂU HỎI SOẠN TRỰC TIẾP (INLINE_QUESTIONS): LƯU ĐỒNG THỜI VÀO NGÂN HÀNG & ĐỀ THI
#         inline_questions = data.get("inline_questions", [])
#         for inline_q in inline_questions:
#             q_dict = inline_q.model_dump() if hasattr(inline_q, "model_dump") else dict(inline_q)
#             q_type = q_dict.get("question_type", "single_choice")
#             q_content = q_dict.get("content", "")
#             q_pts = float(q_dict.get("points", 1.0))
#             q_data = q_dict.get("data", {})

#             # 3a. Lưu 1 bản vào Ngân hàng câu hỏi (exam_id = None)
#             bank_q = Question(
#                 exam_id=None,
#                 question_type=q_type,
#                 content=q_content,
#                 points=q_pts,
#                 data=q_data
#             )
#             _set_model_field(bank_q, ["owner_id", "user_id", "created_by"], final_owner_id)
#             db.add(bank_q)

#             # 3b. Gắn 1 bản sao trực tiếp vào Đề thi này (exam_id = db_exam.exam_id)
#             exam_q = Question(
#                 exam_id=db_exam.exam_id,
#                 question_type=q_type,
#                 content=q_content,
#                 points=q_pts,
#                 data=q_data
#             )
#             _set_model_field(exam_q, ["owner_id", "user_id", "created_by"], final_owner_id)
#             db.add(exam_q)

#         db.commit()
#         db.refresh(db_exam)
#         return db_exam


# crud_exam = CRUDExam()



# code mới



from datetime import datetime, timezone
from decimal import Decimal
from typing import List, Optional, Any
from uuid import UUID
from sqlmodel import Session, select

from app.models.exam import Exam, ExamMatrix, ExamQuestion, ExamType
from app.models.question import Question


def parse_dt(value: Any) -> Optional[datetime]:
    """Đổi chuỗi ISO thành datetime UTC chuẩn (tránh lệch múi giờ +7)."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        dt = value
    else:
        val_str = str(value).strip()
        if val_str.endswith("Z"):
            val_str = val_str[:-1] + "+00:00"
        dt = datetime.fromisoformat(val_str)

    if dt.tzinfo is None:
        local_tz = datetime.now().astimezone().tzinfo
        dt = dt.replace(tzinfo=local_tz)
    return dt.astimezone(timezone.utc)


def _normalize_max_attempts(raw_max: Any) -> Optional[int]:
    """None hoặc <= 0 đều quy ước là KHÔNG GIỚI HẠN số lần thi."""
    if raw_max is None or raw_max == "":
        return None
    try:
        val = int(raw_max)
        return None if val <= 0 else val
    except (ValueError, TypeError):
        return None


class CRUDExam:
    def get_by_id(self, db: Session, exam_id: UUID) -> Optional[Exam]:
        return db.get(Exam, exam_id)

    def get_instructor_exams(self, db: Session, instructor_id: UUID) -> List[Exam]:
        statement = (
            select(Exam)
            .where(Exam.owner_id == instructor_id)
            .order_by(Exam.created_at.desc())
        )
        return db.exec(statement).all()

    def get_by_access_code(self, db: Session, access_code: str) -> Optional[Exam]:
        clean_code = access_code.strip() if access_code else ""
        statement = select(Exam).where(Exam.access_code.ilike(clean_code))
        return db.exec(statement).first()

    def get_exam_matrix(self, db: Session, exam_id: UUID) -> List[ExamMatrix]:
        return db.exec(select(ExamMatrix).where(ExamMatrix.exam_id == exam_id)).all()

    def get_exam_questions(self, db: Session, exam_id: UUID) -> List[Question]:
        """Lấy câu hỏi của đề FIXED theo đúng thứ tự order_no trong bảng exam_question."""
        stmt = (
            select(Question)
            .join(ExamQuestion, ExamQuestion.question_id == Question.question_id)
            .where(ExamQuestion.exam_id == exam_id)
            .order_by(ExamQuestion.order_no.asc())
        )
        questions = db.exec(stmt).all()
        if not questions:
            questions = db.exec(select(Question).where(Question.exam_id == exam_id)).all()
        return questions

    def create_exam(self, db: Session, payload: Any, owner_id: UUID) -> Exam:
        data = payload.model_dump() if hasattr(payload, "model_dump") else dict(payload)

        raw_type = data.get("exam_type", ExamType.FIXED.value)
        exam_type_val = raw_type.value if hasattr(raw_type, "value") else str(raw_type).upper()

        db_exam = Exam(
            owner_id=owner_id,
            subject_id=data.get("subject_id") or None,
            exam_type=exam_type_val,
            exam_name=data.get("exam_name"),
            access_code=str(data.get("access_code", "")).upper().strip(),
            duration_minutes=int(data.get("duration_minutes", 60)),
            allow_review_answers=bool(data.get("allow_review_answers", False)),
            max_attempts=_normalize_max_attempts(data.get("max_attempts")),
            start_at=parse_dt(data.get("start_at")),
            end_at=parse_dt(data.get("end_at")),
            status_id=str(data.get("status_id", "DRAFT")).upper(),
        )
        db.add(db_exam)
        db.flush()
        db.refresh(db_exam)

        # Cơ chế 1: RANDOM / RANDOM_MATRIX -> Lưu luật vào ExamMatrix
        if exam_type_val in (ExamType.RANDOM.value, "RANDOM", "RANDOM_MATRIX"):
            rules = data.get("matrix") or data.get("matrix_rules") or []
            for rule in rules:
                r_level = (
                    rule["level"].value
                    if hasattr(rule["level"], "value")
                    else str(rule["level"]).lower()
                )
                r_type = (
                    rule["question_type"].value
                    if hasattr(rule["question_type"], "value")
                    else str(rule["question_type"]).lower()
                )
                raw_ch = rule.get("chapter_id")
                ch_uuid = (
                    UUID(str(raw_ch))
                    if raw_ch and str(raw_ch) not in ("", "ALL")
                    else None
                )

                db.add(
                    ExamMatrix(
                        exam_id=db_exam.exam_id,
                        chapter_id=ch_uuid,
                        level=r_level,
                        question_type=r_type,
                        quantity=int(rule["quantity"]),
                        points=Decimal(str(rule["points"])),
                    )
                )

        # Cơ chế 2: FIXED -> Gắn question_id vào ExamQuestion + chống lặp câu
        else:
            order_idx = 1
            seen_q_ids = set()
            seen_contents = set()

            # 2a. Câu chọn sẵn từ Ngân hàng
            fixed_items = data.get("fixed_questions") or [
                {"question_id": q_id} for q_id in data.get("question_ids", [])
            ]
            for item in fixed_items:
                q_id = item.get("question_id") if isinstance(item, dict) else item
                if not q_id:
                    continue
                q_uuid = UUID(str(q_id)) if not isinstance(q_id, UUID) else q_id
                if q_uuid in seen_q_ids:
                    continue
                bank_q = db.get(Question, q_uuid)
                if bank_q:
                    seen_q_ids.add(bank_q.question_id)
                    seen_contents.add(bank_q.content.strip().lower())
                    pts = (
                        Decimal(str(item.get("points", bank_q.default_points)))
                        if isinstance(item, dict)
                        else bank_q.default_points
                    )
                    db.add(
                        ExamQuestion(
                            exam_id=db_exam.exam_id,
                            question_id=bank_q.question_id,
                            order_no=order_idx,
                            points=pts,
                        )
                    )
                    order_idx += 1

            # 2b. Câu soạn trực tiếp lúc tạo đề (bỏ qua nếu đã trùng nội dung trong đề)
            for inline_q in data.get("inline_questions", []):
                q_dict = inline_q.model_dump() if hasattr(inline_q, "model_dump") else dict(inline_q)
                content = str(q_dict.get("content") or q_dict.get("title", "")).strip()
                if not content or content.lower() in seen_contents:
                    continue
                seen_contents.add(content.lower())

                raw_pts = (
                    q_dict.get("default_points")
                    if q_dict.get("default_points") is not None
                    else q_dict.get("points", 1.0)
                )
                pts = Decimal(str(raw_pts))
                ch_raw = q_dict.get("chapter_id")
                ch_uuid = UUID(str(ch_raw)) if ch_raw and str(ch_raw) not in ("", "ALL") else None

                new_q = Question(
                    owner_id=owner_id,
                    chapter_id=ch_uuid,
                    level=str(q_dict.get("level", "medium")).lower(),
                    question_type=str(q_dict.get("question_type") or q_dict.get("type", "single_choice")).lower(),
                    content=content,
                    data=q_dict.get("data") or {},
                    default_points=pts,
                )
                db.add(new_q)
                db.flush()

                seen_q_ids.add(new_q.question_id)
                db.add(
                    ExamQuestion(
                        exam_id=db_exam.exam_id,
                        question_id=new_q.question_id,
                        order_no=order_idx,
                        points=pts,
                    )
                )
                order_idx += 1

        db.commit()
        db.refresh(db_exam)
        return db_exam

    def attach_questions(self, db: Session, exam_id: UUID, items: List[dict]) -> None:
        """Gán thêm câu hỏi từ ngân hàng vào đề FIXED (bỏ qua nếu đã tồn tại)."""
        existing = {
            eq.question_id
            for eq in db.exec(select(ExamQuestion).where(ExamQuestion.exam_id == exam_id)).all()
        }
        for idx, item in enumerate(items, start=len(existing) + 1):
            q_uuid = UUID(str(item["question_id"]))
            if q_uuid in existing:
                continue
            bank_q = db.get(Question, q_uuid)
            if bank_q:
                db.add(
                    ExamQuestion(
                        exam_id=exam_id,
                        question_id=q_uuid,
                        order_no=int(item.get("order_no", idx)),
                        points=Decimal(str(item.get("points", bank_q.default_points))),
                    )
                )
        db.commit()


crud_exam = CRUDExam()