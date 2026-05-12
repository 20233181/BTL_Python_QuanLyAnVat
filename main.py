import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime

class UngDungQuanLyPro:
    def __init__(self, root):
        self.root = root
        self.root.title("PHẦN MỀM QUẢN LÝ CỬA HÀNG BÁN ĐỒ ĂN VẶT")
        self.root.geometry("1400x850")
        self.root.configure(bg="#f5f6fa")
        
        # 1. Ẩn cửa sổ chính để hiện Đăng nhập
        self.root.withdraw() 
        self.cua_so_login()

        # 2. Khởi tạo dữ liệu 
        self.khoi_tao_db_toan_dien()
        self.sidebar_open = True
        self.gio_hang = [] 
        self.menu_buttons = {} 
        self.current_active = ""

        # 3. Định dạng Style cho bảng
        self.style = ttk.Style()
        self.style.theme_use('default')
        self.style.configure("Treeview", rowheight=38, font=("Arial", 12))
        self.style.configure("Treeview.Heading", font=("Arial", 12, "bold"))

    def khoi_tao_db_toan_dien(self):
        conn = sqlite3.connect("cuahang_pro.db")
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS SanPham 
            (id TEXT PRIMARY KEY, ten TEXT, loai TEXT, gia_ban INT, ton_kho TEXT)''')
        # Thêm cột sdt_kh vào đơn hàng
        cursor.execute('''CREATE TABLE IF NOT EXISTS DonHang 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, thoi_gian TEXT, tong_tien INT, sdt_kh TEXT)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS KhachHang 
            (sdt TEXT PRIMARY KEY, ten TEXT, diem INT DEFAULT 0)''')
        # Bảng Khuyến mãi
        cursor.execute('''CREATE TABLE IF NOT EXISTS KhuyenMai (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ten_km TEXT,
                    phan_tram REAL,
                    ngay_bat_dau TEXT,
                    ngay_ket_thuc TEXT)''')
        # Bảng chi tiết đơn hàng
        cursor.execute('''CREATE TABLE IF NOT EXISTS ChiTietDonHang (
                            id_don_hang INTEGER,
                            ten_mon TEXT,
                            so_luong INTEGER,
                            thanh_tien INTEGER)''')
        #Bảng Nhân viên
        cursor.execute('CREATE TABLE IF NOT EXISTS NhanVien (user TEXT PRIMARY KEY, ten TEXT, quyen TEXT, sdt TEXT, luong INT DEFAULT 0, loi INT DEFAULT 0)')
        conn.commit()
        conn.close()

    def tao_header(self):
        header = tk.Frame(self.root, bg="#2f3640", height=70)
        header.pack(side=tk.TOP, fill=tk.X)
        self.btn_menu = tk.Label(header, text="  ☰  ", font=("Arial", 26), bg="#2f3640", fg="white", cursor="hand2")
        self.btn_menu.pack(side=tk.LEFT, padx=15, pady=5)
        self.btn_menu.bind("<Button-1>", lambda e: self.toggle_sidebar())
        tk.Label(header, text="HỆ THỐNG QUẢN LÝ CỬA HÀNG ĂN VẶT", font=("Helvetica", 18, "bold"), bg="#2f3640", fg="white").pack(side=tk.LEFT, padx=15)

    def tao_sidebar_moi(self):
        self.sidebar = tk.Frame(self.body_frame, bg="#353b48", width=270)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        menu_items = [
            ("Quản lý Sản phẩm", self.man_hinh_san_pham),
            ("Quản lý Đơn hàng", self.man_hinh_don_hang),
            ("Quản lý Kho", self.man_hinh_kho),
            ("Quản lý Khách hàng", self.man_hinh_khach_hang),
            ("Quản lý Nhân viên", self.man_hinh_nhan_vien),
            ("Doanh thu & Tài chính", self.man_hinh_doanh_thu),
            ("Khuyến mãi", self.man_hinh_khuyen_mai),
            ("Báo cáo & Thống kê", self.man_hinh_thong_ke)
        ]

        for text, cmd in menu_items:
            btn = tk.Label(self.sidebar, text=text, font=("Arial", 13, "bold"), anchor="w", bg="#353b48", fg="white", padx=25, pady=20, cursor="hand2")
            btn.pack(fill=tk.X)
            self.menu_buttons[text] = btn
            btn.bind("<Button-1>", lambda e, c=cmd, t=text: self.click_menu(c, t))
            btn.bind("<Enter>", lambda e, t=text: self.on_hover(t))
            btn.bind("<Leave>", lambda e, t=text: self.on_leave(t))

    def click_menu(self, command, text):
        for btn_text, btn_widget in self.menu_buttons.items():
            btn_widget.configure(bg="#353b48")
        self.current_active = text
        self.menu_buttons[text].configure(bg="#4b5463")
        command()

    def on_hover(self, text):
        if self.current_active != text: self.menu_buttons[text].configure(bg="#4b5463")

    def on_leave(self, text):
        if self.current_active != text: self.menu_buttons[text].configure(bg="#353b48")

    def toggle_sidebar(self):
        if self.sidebar_open: self.sidebar.pack_forget(); self.sidebar_open = False
        else: self.sidebar.pack(side=tk.LEFT, fill=tk.Y, before=self.main_content); self.sidebar_open = True

    # --- 1. SẢN PHẨM ---
    def man_hinh_san_pham(self):
        self.clear_content()
        tk.Label(self.main_content, text="QUẢN LÝ SẢN PHẨM", font=("Arial", 22, "bold"), bg="#f5f6fa").pack(pady=15)
        f = tk.LabelFrame(self.main_content, text=" Thông tin món ăn ", bg="white", font=("Arial", 12, "bold"), padx=20, pady=20)
        f.pack(fill=tk.X, pady=10)
        
        tk.Label(f, text="Mã ID:", bg="white", font=("Arial", 12, "bold")).grid(row=0, column=0)
        self.e_id = tk.Entry(f, font=("Arial", 12), width=8); self.e_id.grid(row=0, column=1, padx=10)
        tk.Label(f, text="Tên món:", bg="white", font=("Arial", 12, "bold")).grid(row=0, column=2)
        self.e_ten = tk.Entry(f, font=("Arial", 12), width=18); self.e_ten.grid(row=0, column=3, padx=10)
        
        tk.Label(f, text="Loại:", bg="white", font=("Arial", 12, "bold")).grid(row=0, column=4)
        self.c_loai = ttk.Combobox(f, font=("Arial", 12), width=12, state="readonly")
        self.c_loai['values'] = ("Đồ ăn", "Đồ uống", "Ăn vặt", "Topping", "Khác")
        self.c_loai.current(0)
        self.c_loai.grid(row=0, column=5, padx=10)
        
        tk.Label(f, text="Giá:", bg="white", font=("Arial", 12, "bold")).grid(row=0, column=6)
        self.e_ban = tk.Entry(f, font=("Arial", 12), width=10); self.e_ban.grid(row=0, column=7, padx=10)
        
        btn_f = tk.Frame(f, bg="white")
        btn_f.grid(row=0, column=8, padx=10)
        self.tao_nut(btn_f, "LƯU", "#27ae60", self.luu_sp).pack(side=tk.LEFT, padx=5)
        self.tao_nut(btn_f, "XÓA", "#e74c3c", self.xoa_sp).pack(side=tk.LEFT, padx=5)

        self.tree_sp = ttk.Treeview(self.main_content, columns=("id", "ten", "loai", "ban", "ton"), show="headings")
        for col, head in zip(self.tree_sp["columns"], ["Mã", "Tên", "Loại", "Giá", "Tồn"]):
            self.tree_sp.heading(col, text=head)
            self.tree_sp.column(col, anchor="center")
        self.tree_sp.pack(fill=tk.BOTH, expand=True, pady=15)
        self.load_sp()

    def luu_sp(self):
        try:
            conn = sqlite3.connect("cuahang_pro.db")
            conn.execute("INSERT OR REPLACE INTO SanPham (id, ten, loai, gia_ban) VALUES (?,?,?,?)", 
                         (self.e_id.get(), self.e_ten.get(), self.c_loai.get(), int(self.e_ban.get())))
            conn.commit(); conn.close(); self.load_sp(); self.reset_entry([self.e_id, self.e_ten, self.e_ban])
        except: messagebox.showerror("Lỗi", "Giá phải là số!")

    def xoa_sp(self):
        sel = self.tree_sp.selection()
        if sel:
            ma = self.tree_sp.item(sel)['values'][0]
            if messagebox.askyesno("Xác nhận", f"Xóa món {ma}?"):
                conn = sqlite3.connect("cuahang_pro.db"); conn.execute("DELETE FROM SanPham WHERE id=?", (ma,)); conn.commit(); conn.close(); self.load_sp()

    def load_sp(self):
        for i in self.tree_sp.get_children(): self.tree_sp.delete(i)
        conn = sqlite3.connect("cuahang_pro.db")
        # Định nghĩa thứ tự ưu tiên: Đồ ăn (1), Đồ uống (2), Ăn vặt (3), Topping (4), Khác (5)
        query = """
            SELECT id, ten, loai, gia_ban, ton_kho FROM SanPham 
            ORDER BY 
                CASE loai 
                    WHEN 'Đồ ăn' THEN 1 
                    WHEN 'Đồ uống' THEN 2 
                    WHEN 'Ăn vặt' THEN 3 
                    WHEN 'Topping' THEN 4 
                    ELSE 5 
                END ASC, 
                CAST(id AS INTEGER) ASC
        """
        for r in conn.execute(query):
            self.tree_sp.insert("", tk.END, values=(r[0], r[1], r[2], f"{r[3]:,} VNĐ", r[4]))
        conn.close()

    # --- 2. ĐƠN HÀNG ---
    def man_hinh_don_hang(self):
        self.clear_content()
        tk.Label(self.main_content, text="QUẦY BÁN HÀNG TẠI CHỖ", font=("Arial", 22, "bold"), bg="#f5f6fa").pack(pady=10)
        
        container = tk.Frame(self.main_content, bg="#f5f6fa")
        container.pack(fill=tk.BOTH, expand=True)
        
        # BÊN TRÁI: DANH MỤC
        left = tk.Frame(container, bg="#f5f6fa")
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 20))
        
        tk.Label(left, text="Chọn món ăn", font=("Arial", 12, "bold"), bg="#f5f6fa").pack(anchor="w")
        self.tree_ban = ttk.Treeview(left, columns=("id", "ten", "gia", "ton"), show="headings")
        self.tree_ban.heading("id", text="Mã"); self.tree_ban.heading("ten", text="Tên món"); self.tree_ban.heading("gia", text="Giá"); self.tree_ban.heading("ton", text="Tồn")
        self.tree_ban.column("id", width=80, anchor="center", stretch=False)
        self.tree_ban.column("ten", width=250, anchor="w", stretch=True)
        self.tree_ban.column("gia", width=100, anchor="e", stretch=False)
        self.tree_ban.column("ton", width=80, anchor="center", stretch=False)
        self.tree_ban.pack(fill=tk.BOTH, expand=True)
        
        qty_f = tk.Frame(left, bg="#f5f6fa", pady=15)
        qty_f.pack(fill=tk.X)
        tk.Label(qty_f, text="Số lượng:", font=("Arial", 12, "bold"), bg="#f5f6fa").pack(side=tk.LEFT)
        self.e_sl_mua = tk.Entry(qty_f, font=("Arial", 14), width=8, justify="center")
        self.e_sl_mua.insert(0, "1")
        self.e_sl_mua.pack(side=tk.LEFT, padx=15)
        self.tao_nut(qty_f, "THÊM VÀO GIỎ", "#27ae60", self.them_vao_gio_sl).pack(side=tk.LEFT)

        # BÊN PHẢI: HÓA ĐƠN
        right = tk.Frame(container, bg="white", bd=1, relief=tk.SOLID, width=500)
        right.pack(side=tk.RIGHT, fill=tk.Y); right.pack_propagate(False) 
        tk.Label(right, text="HÓA ĐƠN TẠM TÍNH", font=("Arial", 15, "bold"), bg="white").pack(pady=15)
        tk.Label(right, text="SĐT Khách (tích điểm):", font=("Arial", 10), bg="white").pack()
        self.e_kh_check = tk.Entry(right, font=("Arial", 12), justify="center")
        self.e_kh_check.pack(pady=5)
        self.tree_cart = ttk.Treeview(right, columns=("ten", "sl", "tien"), show="headings")
        self.tree_cart.heading("ten", text="Tên sản phẩm"); self.tree_cart.heading("sl", text="SL"); self.tree_cart.heading("tien", text="Thành tiền")
        self.tree_cart.column("ten", width=220, anchor="w", stretch=True); self.tree_cart.column("sl", width=70, anchor="center", stretch=False); self.tree_cart.column("tien", width=150, anchor="e", stretch=False)
        self.tree_cart.pack(fill=tk.BOTH, expand=True, padx=10)
        
        bottom_f = tk.Frame(right, bg="white"); bottom_f.pack(fill=tk.X, pady=20)
        self.lbl_tong = tk.Label(bottom_f, text="TỔNG: 0 VND", font=("Arial", 22, "bold"), fg="#e74c3c", bg="white"); self.lbl_tong.pack()
        
        btn_f = tk.Frame(bottom_f, bg="white"); btn_f.pack(pady=15)
        self.tao_nut(btn_f, "THANH TOÁN", "#3498db", self.thanh_toan).pack(side=tk.LEFT, padx=10)
        self.tao_nut(btn_f, "HỦY ĐƠN", "#95a5a6", self.huy_don).pack(side=tk.LEFT, padx=10)
        
        self.load_ban()

    def load_ban(self):
        for i in self.tree_ban.get_children(): self.tree_ban.delete(i)
        conn = sqlite3.connect("cuahang_pro.db")
        query = """
            SELECT id, ten, gia_ban, ton_kho FROM SanPham 
            ORDER BY 
                CASE loai 
                    WHEN 'Đồ ăn' THEN 1 
                    WHEN 'Đồ uống' THEN 2 
                    WHEN 'Ăn vặt' THEN 3 
                    WHEN 'Topping' THEN 4 
                    ELSE 5 
                END ASC, 
                CAST(id AS INTEGER) ASC
        """
        for r in conn.execute(query): 
            self.tree_ban.insert("", tk.END, values=(r[0], r[1], f"{r[2]:,} VNĐ", r[3]))
        conn.close()

    def them_vao_gio_sl(self):
        sel = self.tree_ban.selection()
        if not sel: return
        
        it = self.tree_ban.item(sel)['values']
        trang_thai_kho = str(it[3]) # Lấy chữ "Còn hàng" hoặc "Hết hàng"
        
        if trang_thai_kho == "Hết hàng":
            messagebox.showwarning("Hết hàng", "Món này hiện đã hết, vui lòng chọn món khác!")
            return
            
        try:
            sl = int(self.e_sl_mua.get())
            gia = int(str(it[2]).replace(',', '').replace(' VNĐ', ''))
            for r in self.gio_hang:
                if r[0] == it[0]:
                    r[2] += sl
                    self.up_cart()
                    return
            self.gio_hang.append([it[0], it[1], sl, gia])
            self.up_cart()
        except: pass

    def up_cart(self):
        for i in self.tree_cart.get_children(): self.tree_cart.delete(i)
        tong = 0
        for r in self.gio_hang:
            tt = r[2]*r[3]
            # Thêm VNĐ vào cột thành tiền trong giỏ hàng
            self.tree_cart.insert("", tk.END, values=(r[1], r[2], f"{tt:,} VNĐ"))
            tong += tt
        self.lbl_tong.config(text=f"TỔNG: {tong:,} VNĐ")

    def thanh_toan(self):
        # 1. Kiểm tra giỏ hàng xem có món nào chưa
        if not self.gio_hang:
            messagebox.showwarning("Chú ý", "Giỏ hàng đang trống!")
            return
        
        # 2. Lấy ngày hiện tại để tính khuyến mãi cộng dồn
        hom_nay = datetime.now().strftime("%Y-%m-%d")
        conn = sqlite3.connect("cuahang_pro.db")
        cursor = conn.cursor()
        
        try:
            # 3. Tính toán khuyến mãi (logic cộng dồn % theo ngày)
            query_km = "SELECT phan_tram FROM KhuyenMai WHERE ngay_bat_dau <= ? AND ngay_ket_thuc >= ?"
            list_km = cursor.execute(query_km, (hom_nay, hom_nay)).fetchall()
            tong_pt_giam = sum(km[0] for km in list_km)
            
            # 4. Tính toán số tiền
            tong_goc = sum(r[2] * r[3] for r in self.gio_hang) 
            so_tien_giam = tong_goc * (tong_pt_giam / 100)
            thanh_tien = tong_goc - so_tien_giam
            sdt_khach = self.e_kh_check.get()
            
            # 5. Xác nhận và lưu dữ liệu
            thông_tin = f"Tổng: {tong_goc:,} VNĐ\nGiảm ({tong_pt_giam}%): -{so_tien_giam:,} VNĐ\nThành tiền: {thanh_tien:,} VNĐ"
            if messagebox.askyesno("Xác nhận thanh toán", thông_tin):
                # Lưu vào bảng DonHang (Hóa đơn tổng)
                cursor.execute("INSERT INTO DonHang (thoi_gian, tong_tien, sdt_kh) VALUES (?, ?, ?)",
                             (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), thanh_tien, sdt_khach))
                
                # Lấy ID của hóa đơn vừa tạo để nối với bảng Chi tiết
                id_hd = cursor.lastrowid
                
                # Lưu từng món trong giỏ vào bảng ChiTietDonHang
                for item in self.gio_hang:
                    # item[1]: tên món, item[2]: số lượng, item[3]: giá đơn lẻ
                    cursor.execute("INSERT INTO ChiTietDonHang VALUES (?, ?, ?, ?)",
                                 (id_hd, item[1], item[2], item[2] * item[3]))
                
                # Cập nhật tích điểm cho khách hàng
                if sdt_khach:
                    cursor.execute("UPDATE KhachHang SET diem = diem + 1 WHERE sdt = ?", (sdt_khach,))
                
                conn.commit()
                self.gio_hang = [] # Xóa sạch giỏ hàng sau khi mua
                self.e_kh_check.delete(0, tk.END)
                messagebox.showinfo("Thành công", "Thanh toán và lưu hóa đơn hoàn tất!")
                self.man_hinh_don_hang() # Reset lại màn hình bán hàng
                
        except Exception as e:
            conn.rollback() # Nếu có lỗi thì không lưu gì cả để tránh sai lệch dữ liệu
            messagebox.showerror("Lỗi hệ thống", f"Lỗi thanh toán chi tiết: {e}")
        finally:
            conn.close()

    def huy_don(self): self.gio_hang = []; self.up_cart()

    # --- CÁC MODULE KHÁC ---
    def man_hinh_kho(self):
        self.clear_content()
        tk.Label(self.main_content, text="QUẢN LÝ TRẠNG THÁI KHO", font=("Arial", 22, "bold"), bg="#f5f6fa").pack(pady=15)
        
        # Frame chứa các nút bấm trạng thái
        f = tk.Frame(self.main_content, bg="white", padx=20, pady=20)
        f.pack(fill=tk.X)
        
        tk.Label(f, text="Cập nhật trạng thái món đang chọn:", bg="white", font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=10)
        
        # Nút bấm thay thế cho ô nhập số
        self.tao_nut(f, "CÒN HÀNG", "#27ae60", lambda: self.cap_nhat_trang_thai("Còn hàng")).pack(side=tk.LEFT, padx=10)
        self.tao_nut(f, "HẾT HÀNG", "#e74c3c", lambda: self.cap_nhat_trang_thai("Hết hàng")).pack(side=tk.LEFT, padx=10)
        
        self.tree_kho = ttk.Treeview(self.main_content, columns=("id", "ten", "ton"), show="headings")
        for c, h in zip(self.tree_kho["columns"], ["Mã ID", "Tên sản phẩm", "Trạng thái"]): 
            self.tree_kho.heading(c, text=h)
            self.tree_kho.column(c, anchor="center")
        self.tree_kho.pack(fill=tk.BOTH, expand=True, pady=10)
        self.load_kho()
    
    def cap_nhat_trang_thai(self, trang_thai):
        sel = self.tree_kho.selection()
        if not sel:
            messagebox.showwarning("Chú ý", "Vui lòng chọn món cần cập nhật!")
            return
        
        ma = self.tree_kho.item(sel)['values'][0]
        conn = sqlite3.connect("cuahang_pro.db")
        # Lưu trực tiếp chữ "Còn hàng" hoặc "Hết hàng" vào cột ton_kho
        conn.execute("UPDATE SanPham SET ton_kho = ? WHERE id=?", (trang_thai, ma))
        conn.commit()
        conn.close()
        self.load_kho()

    def nhap_kho(self):
        sel = self.tree_kho.selection()
        if sel:
            ma = self.tree_kho.item(sel)['values'][0]
            try:
                conn = sqlite3.connect("cuahang_pro.db"); conn.execute("UPDATE SanPham SET ton_kho = ton_kho + ? WHERE id=?", (int(self.e_kho.get()), ma)); conn.commit(); conn.close(); self.load_kho(); self.e_kho.delete(0, tk.END)
            except: pass

    def load_kho(self):
        for i in self.tree_kho.get_children(): self.tree_kho.delete(i)
        conn = sqlite3.connect("cuahang_pro.db")
        query = """
            SELECT id, ten, ton_kho FROM SanPham 
            ORDER BY 
                CASE loai 
                    WHEN 'Đồ ăn' THEN 1 
                    WHEN 'Đồ uống' THEN 2 
                    WHEN 'Ăn vặt' THEN 3 
                    WHEN 'Topping' THEN 4 
                    ELSE 5 
                END ASC, 
                CAST(id AS INTEGER) ASC
        """
        for r in conn.execute(query):
            self.tree_kho.insert("", tk.END, values=r)
        conn.close()

    def man_hinh_khach_hang(self):
        self.clear_content()
        tk.Label(self.main_content, text="QUẢN LÝ KHÁCH HÀNG", font=("Arial", 22, "bold"), bg="#f5f6fa").pack(pady=15)
        f = tk.LabelFrame(self.main_content, text=" Khách mới ", bg="white", font=("Arial", 12, "bold"), padx=15, pady=15)
        f.pack(fill=tk.X)
        tk.Label(f, text="SĐT:", bg="white", font=("Arial", 12, "bold")).grid(row=0, column=0); self.e_kh_sdt = tk.Entry(f, font=("Arial", 12)); self.e_kh_sdt.grid(row=0, column=1, padx=5)
        tk.Label(f, text="Tên:", bg="white", font=("Arial", 12, "bold")).grid(row=0, column=2); self.e_kh_ten = tk.Entry(f, font=("Arial", 12)); self.e_kh_ten.grid(row=0, column=3, padx=5)
        self.tao_nut(f, "LƯU", "#2ecc71", self.luu_kh).grid(row=0, column=4, padx=10)
        self.tao_nut(f, "CẬP NHẬT ĐIỂM", "#3498db", self.dong_bo_diem).grid(row=0, column=5, padx=10)
        self.tree_kh = ttk.Treeview(self.main_content, columns=("sdt", "ten", "diem"), show="headings")
        for c, h in zip(self.tree_kh["columns"], ["SĐT", "Tên", "Điểm"]): self.tree_kh.heading(c, text=h)
        self.tree_kh.pack(fill=tk.BOTH, expand=True, pady=10); self.load_kh()

    def luu_kh(self):
        conn = sqlite3.connect("cuahang_pro.db"); conn.execute("INSERT OR REPLACE INTO KhachHang (sdt, ten) VALUES (?,?)", (self.e_kh_sdt.get(), self.e_kh_ten.get())); conn.commit(); conn.close(); self.load_kh()

    def load_kh(self):
        for i in self.tree_kh.get_children(): self.tree_kh.delete(i)
        conn = sqlite3.connect("cuahang_pro.db")
        for r in conn.execute("SELECT sdt, ten, diem FROM KhachHang"): self.tree_kh.insert("", tk.END, values=r)
        conn.close()
    
    def dong_bo_diem(self):
        conn = sqlite3.connect("cuahang_pro.db")
        cursor = conn.cursor()
        try:
            khach_hangs = cursor.execute("SELECT sdt FROM KhachHang").fetchall()
            for kh in khach_hangs:
                sdt = kh[0]
                # Đếm số đơn trong bảng DonHang để tính điểm
                so_don = cursor.execute("SELECT COUNT(*) FROM DonHang WHERE sdt_kh = ?", (sdt,)).fetchone()[0]
                cursor.execute("UPDATE KhachHang SET diem = ? WHERE sdt = ?", (so_don, sdt))
            conn.commit()
            self.load_kh()
            messagebox.showinfo("Thành công", "Đã cập nhật lại điểm dựa trên lịch sử doanh thu!")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đồng bộ: {e}")
        finally:
            conn.close()

    def man_hinh_nhan_vien(self):
        self.clear_content()
        tk.Label(self.main_content, text="QUẢN LÝ NHÂN VIÊN", font=("Arial", 22, "bold"), bg="#f5f6fa").pack(pady=15)
        
        # Khung nhập liệu cố định
        f = tk.LabelFrame(self.main_content, text=" Thông tin nhân viên mới ", bg="white", font=("Arial", 12, "bold"), padx=15, pady=15)
        f.pack(fill=tk.X, pady=10)

        # Hàng 1: Mã NV và Họ Tên
        tk.Label(f, text="Mã NV:", bg="white", font=("Arial", 11, "bold")).grid(row=0, column=0, sticky="w")
        self.e_unv = tk.Entry(f, font=("Arial", 11)); self.e_unv.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(f, text="Họ Tên:", bg="white", font=("Arial", 11, "bold")).grid(row=0, column=2, sticky="w")
        self.e_tnv = tk.Entry(f, font=("Arial", 11)); self.e_tnv.grid(row=0, column=3, padx=10, pady=5)

        # Hàng 2: Chức vụ và SĐT
        tk.Label(f, text="Chức vụ:", bg="white", font=("Arial", 11, "bold")).grid(row=1, column=0, sticky="w")
        self.e_qnv = tk.Entry(f, font=("Arial", 11)); self.e_qnv.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(f, text="Số điện thoại:", bg="white", font=("Arial", 11, "bold")).grid(row=1, column=2, sticky="w")
        self.e_snv = tk.Entry(f, font=("Arial", 11)); self.e_snv.grid(row=1, column=3, padx=10, pady=5)

        # Cụm nút bấm quản lý chính (Lưu/Xóa)
        btn_frame = tk.Frame(f, bg="white")
        btn_frame.grid(row=0, column=4, rowspan=2, padx=20)
        self.tao_nut(btn_frame, "LƯU NV", "#27ae60", self.luu_nv).pack(side=tk.LEFT, padx=5)
        self.tao_nut(btn_frame, "XÓA NV", "#e67e22", self.xoa_nv).pack(side=tk.LEFT, padx=5)

        # Bảng hiển thị danh sách nhân viên
        self.tree_nv = ttk.Treeview(self.main_content, columns=("id", "ten", "cv", "sdt", "luong", "loi"), show="headings")
        for c, h in zip(self.tree_nv["columns"], ["Mã NV", "Họ Tên", "Chức Vụ", "SĐT", "Công/Lương", "Lỗi/Trừ"]): 
            self.tree_nv.heading(c, text=h)
            self.tree_nv.column(c, anchor="center", width=120)
        self.tree_nv.pack(fill=tk.BOTH, expand=True, pady=10)

        # Cụm nút bấm tác vụ (Chấm công/Ghi lỗi)
        f_action = tk.Frame(self.main_content, bg="#f5f6fa")
        f_action.pack(pady=10)
        self.tao_nut(f_action, "CHẤM CÔNG (+200k)", "#2ecc71", self.cham_cong).pack(side=tk.LEFT, padx=10)
        self.tao_nut(f_action, "GHI LỖI (-50k)", "#e74c3c", self.ghi_loi).pack(side=tk.LEFT, padx=10)

        self.load_nv()
   
    def luu_nv(self):
        u, t, q, s = self.e_unv.get(), self.e_tnv.get(), self.e_qnv.get(), self.e_snv.get()
        if not u: return
        conn = sqlite3.connect("cuahang_pro.db")
        conn.execute("INSERT OR REPLACE INTO NhanVien (user, ten, quyen, sdt, luong, loi) VALUES (?,?,?,?,0,0)", (u,t,q,s))
        conn.commit(); conn.close()
        for e in [self.e_unv, self.e_tnv, self.e_qnv, self.e_snv]: e.delete(0, tk.END)
        self.load_nv()

    def xoa_nv(self):
        sel = self.tree_nv.selection()
        if not sel: return
        ma = self.tree_nv.item(sel)['values'][0]
        if messagebox.askyesno("Xác nhận", f"Xóa nhân viên {ma}?"):
            conn = sqlite3.connect("cuahang_pro.db")
            conn.execute("DELETE FROM NhanVien WHERE user=?", (ma,))
            conn.commit(); conn.close(); self.load_nv()

    def load_nv(self):
        for i in self.tree_nv.get_children(): self.tree_nv.delete(i)
        conn = sqlite3.connect("cuahang_pro.db")
        for r in conn.execute("SELECT user, ten, quyen, sdt, luong, loi FROM NhanVien"):
            self.tree_nv.insert("", tk.END, values=(r[0], r[1], r[2], r[3], f"{r[4]:,}", f"{r[5]:,}"))
        conn.close()
    
    def cham_cong(self):
        sel = self.tree_nv.selection()
        if not sel: return
        ma_nv = self.tree_nv.item(sel)['values'][0]
        conn = sqlite3.connect("cuahang_pro.db")
        # Mỗi lần chấm công cộng thêm 200.000 (ví dụ)
        conn.execute("UPDATE NhanVien SET luong = luong + 200000 WHERE user=?", (ma_nv,))
        conn.commit(); conn.close()
        self.load_nv()
        messagebox.showinfo("Xong", "Đã chấm công cho nhân viên!")

    def ghi_loi(self):
        sel = self.tree_nv.selection()
        if not sel: return
        ma_nv = self.tree_nv.item(sel)['values'][0]
        conn = sqlite3.connect("cuahang_pro.db")
        # Mỗi lần vi phạm trừ 50.000 (ví dụ)
        conn.execute("UPDATE NhanVien SET loi = loi + 50000 WHERE user=?", (ma_nv,))
        conn.commit(); conn.close()
        self.load_nv()
        messagebox.showwarning("Cảnh báo", "Đã ghi nhận lỗi và trừ lương!")
    
    def man_hinh_doanh_thu(self):
        self.clear_content()
        tk.Label(self.main_content, text="BÁO CÁO DOANH THU", font=("Arial", 22, "bold"), bg="#f5f6fa").pack(pady=15)
        # Thêm cột "Khách hàng" vào bảng
        tree = ttk.Treeview(self.main_content, columns=("id", "tg", "kh", "tien"), show="headings")
        for c, h in zip(tree["columns"], ["HD", "Thời gian", "Khách hàng (SĐT)", "Tổng tiền"]): 
            tree.heading(c, text=h)
        tree.pack(fill=tk.BOTH, expand=True)
        
        conn = sqlite3.connect("cuahang_pro.db")
        t = 0
        # Truy vấn lấy thêm cột sdt_kh
        for r in conn.execute("SELECT id, thoi_gian, sdt_kh, tong_tien FROM DonHang ORDER BY id DESC"):
            tree.insert("", tk.END, values=(r[0], r[1], r[2], f"{r[3]:,} VNĐ"))
            t += r[3]
        tk.Label(self.main_content, text=f"TỔNG CỘNG: {t:,} VND", font=("Arial", 20, "bold"), fg="blue", bg="#f5f6fa").pack(pady=20)

    def man_hinh_khuyen_mai(self):
        self.clear_content()
        tk.Label(self.main_content, text="QUẢN LÝ KHUYẾN MÃI", font=("Arial", 22, "bold"), bg="#f5f6fa").pack(pady=15)
        
        # Khung nhập liệu chia làm 2 hàng để không bị khuất
        f = tk.LabelFrame(self.main_content, text=" Thiết lập chương trình ", bg="white", font=("Arial", 12, "bold"), padx=15, pady=15)
        f.pack(fill=tk.X, pady=10)

        # Hàng 1: Tên KM và Phần trăm
        tk.Label(f, text="Tên KM:", bg="white", font=("Arial", 11, "bold")).grid(row=0, column=0, sticky="w")
        self.e_tkm = tk.Entry(f, font=("Arial", 11)); self.e_tkm.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(f, text="Phần trăm (%):", bg="white", font=("Arial", 11, "bold")).grid(row=0, column=2, sticky="w")
        self.e_pkm = tk.Entry(f, font=("Arial", 11)); self.e_pkm.grid(row=0, column=3, padx=10, pady=5)

        # Hàng 2: Ngày bắt đầu và Ngày kết thúc (Thêm mới ở đây)
        tk.Label(f, text="Từ ngày (DD/MM/YYYY):", bg="white", font=("Arial", 11, "bold")).grid(row=1, column=0, sticky="w")
        self.e_nbd = tk.Entry(f, font=("Arial", 11)); self.e_nbd.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(f, text="Đến ngày (DD/MM/YYYY):", bg="white", font=("Arial", 11, "bold")).grid(row=1, column=2, sticky="w")
        self.e_nkt = tk.Entry(f, font=("Arial", 11)); self.e_nkt.grid(row=1, column=3, padx=10, pady=5)

        # Cụm nút bấm Lưu/Xóa ở bên phải
        btn_f = tk.Frame(f, bg="white")
        btn_f.grid(row=0, column=4, rowspan=2, padx=20)
        self.tao_nut(btn_f, "LƯU KM", "#27ae60", self.luu_km).pack(side=tk.LEFT, padx=5)
        self.tao_nut(btn_f, "XÓA KM", "#e67e22", self.xoa_km).pack(side=tk.LEFT, padx=5)

        # Sau đó mới đến phần tạo Treeview và load_km()
        self.tree_km = ttk.Treeview(self.main_content, columns=("id", "ten", "pt", "bd", "kt"), show="headings")
        for c, h in zip(self.tree_km["columns"], ["ID", "Tên KM", "% Giảm", "Bắt đầu", "Kết thúc"]):
            self.tree_km.heading(c, text=h)
            self.tree_km.column(c, anchor="center")
        self.tree_km.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.load_km()

    def luu_km(self):
        t, p, bd_raw, kt_raw = self.e_tkm.get(), self.e_pkm.get(), self.e_nbd.get(), self.e_nkt.get()
        if not all([t, p, bd_raw, kt_raw]):
            messagebox.showwarning("Chú ý", "Vui lòng nhập đầy đủ thông tin!")
            return
        
        try:
            # Chuyển đổi định dạng DD/MM/YYYY -> YYYY-MM-DD để máy hiểu
            bd = datetime.strptime(bd_raw, "%d/%m/%Y").strftime("%Y-%m-%d")
            kt = datetime.strptime(kt_raw, "%d/%m/%Y").strftime("%Y-%m-%d")
            
            conn = sqlite3.connect("cuahang_pro.db")
            conn.execute("INSERT INTO KhuyenMai (ten_km, phan_tram, ngay_bat_dau, ngay_ket_thuc) VALUES (?, ?, ?, ?)", 
                         (t, p, bd, kt))
            conn.commit()
            conn.close()
            
            # Xóa trắng các ô nhập sau khi lưu
            for e in [self.e_tkm, self.e_pkm, self.e_nbd, self.e_nkt]:
                e.delete(0, tk.END)
            
            self.load_km()
            messagebox.showinfo("Thành công", "Đã lưu chương trình khuyến mãi!")
        except ValueError:
            messagebox.showerror("Lỗi định dạng", "Vui lòng nhập ngày theo dạng: Ngày/Tháng/Năm (VD: 10/05/2026)")

    def load_km(self):
        for i in self.tree_km.get_children(): self.tree_km.delete(i)
        conn = sqlite3.connect("cuahang_pro.db")
        for r in conn.execute("SELECT id, ten_km, phan_tram, ngay_bat_dau, ngay_ket_thuc FROM KhuyenMai"):
            # Đổi định dạng ngày từ Database ra hiển thị
            bd_vn = datetime.strptime(r[3], "%Y-%m-%d").strftime("%d/%m/%Y")
            kt_vn = datetime.strptime(r[4], "%Y-%m-%d").strftime("%d/%m/%Y")
            self.tree_km.insert("", tk.END, values=(r[0], r[1], r[2], bd_vn, kt_vn))
        conn.close()

    def xoa_km(self):
        sel = self.tree_km.selection()
        if not sel: return
        id_km = self.tree_km.item(sel)['values'][0]
        if messagebox.askyesno("Xác nhận", "Xóa chương trình này?"):
            conn = sqlite3.connect("cuahang_pro.db")
            conn.execute("DELETE FROM KhuyenMai WHERE id=?", (id_km,))
            conn.commit(); conn.close(); self.load_km()
    
    def man_hinh_thong_ke(self):
        self.clear_content()
        tk.Label(self.main_content, text="THỐNG KÊ CHI TIẾT", font=("Arial", 22, "bold"), bg="#f5f6fa").pack()
        
        # Frame chứa các nút lọc
        self.f_filter = tk.Frame(self.main_content, bg="#f5f6fa")
        self.f_filter.pack(pady=5) 

        # Tạo từ điển để quản lý các nút lọc
        self.filter_btns = {}
        filters = [("Ngày", "day"), ("Tuần", "week"), ("Tháng", "month")]
       
        self.tao_nut(self.f_filter, "XUẤT EXCEL", "#27ae60", self.xuat_excel_doanh_thu).pack(side=tk.LEFT, padx=5)
        
        for text, mode in filters:
            # Tạo nút và lưu vào dictionary để đổi màu sau này
            btn = self.tao_nut(self.f_filter, text, "#3498db", lambda m=mode: self.load_bc(m))
            btn.pack(side=tk.LEFT, padx=5)
            self.filter_btns[mode] = btn

        self.tree_bc = ttk.Treeview(self.main_content, columns=("id", "tg", "kh", "tien"), show="headings")
        for c, h in zip(self.tree_bc["columns"], ["HD", "Thời gian", "Khách hàng", "Số tiền"]): 
            self.tree_bc.heading(c, text=h)
        self.tree_bc.pack(fill=tk.BOTH, expand=True)

        self.lbl_tong_bc = tk.Label(self.main_content, text="TỔNG DOANH THU: 0 VNĐ", font=("Arial", 20, "bold"), fg="red", bg="#f5f6fa")
        self.lbl_tong_bc.pack()
        
        # Mặc định chọn "Ngày" khi mới mở
        self.load_bc("day")

    def load_bc(self, kieu):
        # Đổi màu nút để phân biệt đang chọn cái nào
        for mode, btn in self.filter_btns.items():
            if mode == kieu:
                btn.config(bg="#2c3e50") # Màu đậm (xám đen) khi được chọn
            else:
                btn.config(bg="#3498db") # Màu xanh bình thường

        for i in self.tree_bc.get_children(): self.tree_bc.delete(i)
        conn = sqlite3.connect("cuahang_pro.db")
        
        if kieu == "day": filter_sql = "date(thoi_gian) = date('now')"
        elif kieu == "week": filter_sql = "date(thoi_gian) >= date('now', '-7 days')"
        else: filter_sql = "date(thoi_gian) >= date('now', 'start of month')"
        
        t = 0
        for r in conn.execute(f"SELECT id, thoi_gian, sdt_kh, tong_tien FROM DonHang WHERE {filter_sql} ORDER BY id DESC"):
            self.tree_bc.insert("", tk.END, values=(r[0], r[1], r[2], f"{r[3]:,} VNĐ"))
            t += r[3]
        self.lbl_tong_bc.config(text=f"TỔNG DOANH THU: {t:,} VNĐ")
        conn.close()

    def tao_nut(self, p, t, c, cmd):
        n = tk.Label(p, text=t, font=("Arial", 11, "bold"), fg="white", bg=c, padx=20, pady=12, cursor="hand2")
        n.bind("<Button-1>", lambda e: cmd()); return n
    def reset_entry(self, list_e):
        for e in list_e: e.delete(0, tk.END)
    def clear_content(self):
        for widget in self.main_content.winfo_children(): widget.destroy()

    def cua_so_login(self):
        self.login_win = tk.Toplevel(self.root)
        self.login_win.title("Đăng nhập hệ thống")
        self.login_win.geometry("400x300")
        self.login_win.configure(bg="white")
        
        tk.Label(self.login_win, text="ĐĂNG NHẬP", font=("Arial", 18, "bold"), bg="white").pack(pady=20)
        
        tk.Label(self.login_win, text="Tài khoản:", bg="white").pack()
        self.e_user = tk.Entry(self.login_win); self.e_user.pack(pady=5)
        
        tk.Label(self.login_win, text="Mật khẩu:", bg="white").pack()
        self.e_pass = tk.Entry(self.login_win, show="*"); self.e_pass.pack(pady=5)
        
        tk.Button(self.login_win, text="ĐĂNG NHẬP", bg="#3498db", fg="white", 
                  command=self.xac_thuc, width=15).pack(pady=20)

    def xac_thuc(self):
        if self.e_user.get() == "admin" and self.e_pass.get() == "123":
            self.login_win.destroy()
            self.root.deiconify() # Hiện lại màn hình chính
            
            # BẮT ĐẦU VẼ GIAO DIỆN CHÍNH TẠI ĐÂY
            self.tao_header()
            self.body_frame = tk.Frame(self.root, bg="#f5f6fa")
            self.body_frame.pack(fill=tk.BOTH, expand=True)
            
            self.tao_sidebar_moi()
            
            self.main_content = tk.Frame(self.body_frame, bg="#f5f6fa")
            self.main_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            # Mặc định vào màn hình sản phẩm
            self.man_hinh_san_pham() 
        else:
            messagebox.showerror("Lỗi", "Sai tài khoản hoặc mật khẩu!")

    def xuat_excel_doanh_thu(self):
        try:
            import pandas as pd
            conn = sqlite3.connect("cuahang_pro.db")
            # Lấy dữ liệu từ bảng DonHang
            df = pd.read_sql_query("SELECT * FROM DonHang", conn)
            # Xuất ra file Excel
            df.to_excel("BaoCao_DoanhThu.xlsx", index=False)
            conn.close()
            messagebox.showinfo("Thành công", "Đã xuất file BaoCao_DoanhThu.xlsx thành công!")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xuất Excel: {e}")

if __name__ == "__main__":
    root = tk.Tk(); app = UngDungQuanLyPro(root); root.mainloop()