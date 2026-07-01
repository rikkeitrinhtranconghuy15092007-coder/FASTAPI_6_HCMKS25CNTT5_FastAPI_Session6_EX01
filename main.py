from fastapi import FastAPI, HTTPException, Path, Query, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class CourseCreateUpdate(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)


@app.get("/courses")
def get_courses(
    keyword: Optional[str] = Query(None, description="Tìm theo tên hoặc mã khóa học"),
    min_fee: Optional[float] = Query(None, description="học phí tối thiểu "),
    max_fee: Optional[float] = Query(None, description="học phí tối đa "),
):
    result = courses
    if keyword:
        keyword_lower = keyword.lower()
        result = [
            c for c in result 
            if keyword_lower in c["name"].lower() or keyword_lower in c["code"].lower()
        ]
        if min_fee is not None:
            result = [c for c in result if c ["fee"] >= min_fee]

        if max_fee is not None:
            result = [c for c in result if c["fee"] <= max_fee]
    return result


@app.get("/courses/{course_id}")
def get_course_detail(course_id: int = Path(...)):
    for c in courses:
        if c["id"] == course_id:
            return c
    raise HTTPException(status_code=404, detail="Khóa học không tồn tại")

@app.post("/courses", status_code=status.HTTP_201_CREATED)
def create_course(course_in: CourseCreateUpdate):
    for c in courses:
        if c["code"] == course_in.code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mã khóa học đã tồn tại")

    new_id = max(c["id"] for c in courses) + 1 if courses else 1
    new_course = {
        "id": new_id,
        "code": course_in.code,
        "name": course_in.name,
        "duration": course_in.duration,
        "fee": course_in.fee
    }

    courses.append(new_course)
    return {"message": "Khóa học đã được tạo thành công", "course": new_course}


@app.put("/courses/{course_id}")
def update_course(
    course_in: CourseCreateUpdate,  
    course_id: int = Path(...) 
):
    target_course = None
    for c in courses:
        if c["id"] == course_id:
            target_course = c
            break

    if not target_course:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail = "Khóa học không tồn tại")

    for c in courses:
        if c["code"] == course_in.code and c["id"] != course_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mã khóa học đã tồn tại")
        
        target_course["code"] = course_in.code
        target_course["name"] = course_in.name  
        target_course["duration"] = course_in.duration
        target_course["fee"] = course_in.fee

        return {"message": "Khóa học đã được cập nhật thành công", "course": target_course}
    

@app.delete("/courses/{course_id}")
def delete_course(course_id: int = Path(...)):
    for index, c in enumerate(courses):
        if c["id"] == course_id:
            courses.pop(index)
            return {"message": "Khóa học đã được xóa thành công"}
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Khóa học không tồn tại")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

