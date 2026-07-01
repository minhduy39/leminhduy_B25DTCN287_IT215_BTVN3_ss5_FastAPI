from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

"""
1. PHÂN TÍCH BÀI TOÁN (Xác định Input/Output)
   - Input (Dữ liệu nhận vào): Một đối tượng JSON gửi lên từ Client gồm:
     + student_id (Số nguyên): ID của học viên.
     + course_id (Số nguyên): ID của khóa học.
     
   - Output khi thành công:
     + Trả về Status Code: 201 Created (Báo hiệu đã tạo mới thành công).
     + Dữ liệu trả về: Chi tiết phiếu đăng ký mới kèm theo một mã số "id" tự động tăng.
     
   - Output khi thất bại (Bị dính bẫy dữ liệu):
     + Trả về Status Code: 404 Not Found nếu không tìm thấy học viên hoặc khóa học.
     + Trả về Status Code: 400 Bad Request nếu học viên đăng ký trùng hoặc lớp đã đầy sĩ số.
     + Nội dung lỗi kèm theo dạng: {"detail": "Thông báo lỗi chi tiết"}

2. ĐỀ XUẤT HƯỚNG GIẢI QUYẾT (Các bước xử lý logic)
   - Bước 1: Client gửi dữ liệu lên -> FastAPI kiểm tra kiểu dữ liệu thông qua Pydantic.
   - Bước 2: Kiểm tra xem student_id có thực sự tồn tại trong danh sách học viên không.
   - Bước 3: Kiểm tra xem course_id có thực sự tồn tại trong danh sách khóa học không.
   - Bước 4: Kiểm tra xem học viên này trước đó đã đăng ký khóa học này chưa (Tránh đăng ký trùng).
   - Bước 5: Đếm xem khóa học này đã có bao nhiêu người đăng ký, nếu bằng hoặc vượt quá sức chứa (capacity) thì dừng lại.
   - Bước 6: Nếu tất cả đều hợp lệ, lấy ID cuối cùng cộng thêm 1 để làm ID mới, lưu vào danh sách và trả về kết quả.
"""

students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]

courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]

registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]

class RegistrationCreate(BaseModel):
    student_id: int
    course_id: int

@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(payload: RegistrationCreate):
    input_student_id = payload.student_id
    input_course_id = payload.course_id

    student_exists = False
    for s in students:
        if s["id"] == input_student_id:
            student_exists = True
            break 
            
    if student_exists == False:
        raise HTTPException(status_code=404, detail="Student not found")

    found_course = None
    for c in courses:
        if c["id"] == input_course_id:
            found_course = c
            break
            
    if found_course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    for r in registrations:
        if r["student_id"] == input_student_id and r["course_id"] == input_course_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Student already registered this course"
            )

    current_enrolled = 0
    for r in registrations:
        if r["course_id"] == input_course_id:
            current_enrolled = current_enrolled + 1
            
    if current_enrolled >= found_course["capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Course is full"
        )

    if len(registrations) > 0:
        new_id = registrations[-1]["id"] + 1
    else:
        new_id = 1 
        
    new_reg = {
        "id": new_id,
        "student_id": input_student_id,
        "course_id": input_course_id
    }
    registrations.append(new_reg)
    return {
        "message": "Registration created successfully",
        "data": new_reg
    }