from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pymysql

app = FastAPI()

#建立資料庫連線
def get_db_connection():
    return pymysql.connect(
        host='localhost',       
        user='root',           
        password='0718',      
        database='food_db',     #我的資歷庫名稱
        cursorclass=pymysql.cursors.DictCursor  #撈資料用(方便閱讀)
    )


#定義格式
# C Create(包含食物名稱&價格)
class OrderCreate(BaseModel):
    item_name: str
    price: int


# U Update 修改訂單後的格式
class OrderUpdate(BaseModel):
    item_name: str
    price: int
    status: str

#____________CRUD_______________

#C Create(要去postman那邊用POST)
@app.post("/orders") #取名 可修改
def create_order(order: OrderCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        sql = "INSERT INTO orders (item_name, price) VALUES (%s, %s)"
        cursor.execute(sql, (order.item_name, order.price))
        
        conn.commit()  #把資料commit進資料庫
        
        new_id = cursor.lastrowid 
        return {"status": "success", "message": "新增訂單", "order_id": new_id}
        
    except Exception as e: #發生錯誤的情況
        conn.rollback() 
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()



#R Read
@app.get("/orders")
def get_orders():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        sql = "SELECT * FROM orders"
        cursor.execute(sql)
        all_orders = cursor.fetchall()
        return {"status": "success", "data": all_orders}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


#U Update
@app.put("/orders/{order_id}") #後面的order_id是邀修改的訂單號碼
def update_order(order_id: int, order: OrderUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        sql = "UPDATE orders SET item_name=%s, price=%s, status=%s WHERE id=%s"
        cursor.execute(sql, (order.item_name, order.price, order.status, order_id))
        conn.commit()
        
        return {"status": "success", "message": f"第 {order_id} 號訂單已更新"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()


#D Delete
@app.delete("/orders/{order_id}") #後面的order_id是要刪的訂單號碼
def delete_order(order_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        sql = "DELETE FROM orders WHERE id=%s"
        cursor.execute(sql, (order_id,))
        conn.commit()
        
        return {"status": "success", "message": f"第 {order_id} 號訂單已取消"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()