from fastapi import FastAPI, status, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base, get_db


class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)


# Tự động tạo bảng products nếu chưa tồn tại
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"Lưu ý: Không thể khởi tạo bảng cơ sở dữ liệu: {e}")



class ProductCreate(BaseModel):
    sku: str
    name: str
    price: float


# Khởi tạo ứng dụng FastAPI
app = FastAPI(
    title="API Quản lý sản phẩm (Product API)",
    description="Hệ thống quản lý sản phẩm kết nối cơ sở dữ liệu"
)


# Chức năng 1: Tạo mới sản phẩm
@app.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    # Bẫy dữ liệu: Kiểm tra trùng SKU trước khi tạo mới
    existing_product = db.query(ProductModel).filter(ProductModel.sku == product.sku).first()
    if existing_product:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã SKU này đã tồn tại trong hệ thống"
        )
    
    new_product = ProductModel(
        sku=product.sku,
        name=product.name,
        price=product.price
    )
    
    try:
        # Thêm sản phẩm vào phiên làm việc
        db.add(new_product)
        # Xác thực giao dịch (Transaction Commit) để lưu thay đổi vĩnh viễn vào Database
        db.commit()
        # Đồng bộ hóa lại dữ liệu (lấy id tự động sinh từ db)
        db.refresh(new_product)
    except Exception as e:
        # Rollback giao dịch nếu có bất kỳ lỗi nào xảy ra để đảm bảo tính toàn vẹn
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi khi lưu sản phẩm vào database: {str(e)}"
        )
        
    return new_product


# Chức năng 2: Lấy danh sách tất cả sản phẩm (tương tự như btth.py để phục vụ kiểm tra)
@app.get("/products", status_code=status.HTTP_200_OK)
def get_all_products(db: Session = Depends(get_db)):
    products = db.query(ProductModel).all()
    return products
