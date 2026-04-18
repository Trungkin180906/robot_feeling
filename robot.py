import tkinter as tk
import sys
import os
from tkinter import messagebox
import random
sys.setrecursionlimit(10000)#tầng giới hạn đệ quy
class Robot:
    def __init__(self, name, start1, start2):
        self.name=name
        self.start1=start1
        self.start2=start2
        self.path=[]
        self.visited=set()
        self.core=0
    def add_path(self, r, c, value):
        self.r=r
        self.c=c
        self.path.append((r, c, value))#thêm đường đi
        self.visited.add((r, c))#đánh đấu đã đi qua
        self.core+=value#+ value đầu vào 
#đọc file
def read_input(filename='Input.txt'):
    if not os.path.exists(filename):#kiểm tra file có tồn tại hay ko
        with open(filename, 'r') as f:
            f.write('D:\\Input.txt')
    with open(filename, 'r') as f:
        lines=[line.strip() for line in f.readlines() if line.strip()]
        rows, cols=map(int, lines[0].split())
        grid=[]
        for i in range(1, len(lines)):#đọc từng dòng
            grid.append([int(x) for x in lines[i].split()])
        return rows, cols, grid

class App:
    def __init__(self, root, grid, r, c):
        self.root=root
        self.grid=grid
        self.r=r
        self.c=c
        self.root.title('MÔ PHỎNG ROBOT')
        self.cell_size=60

        self.animation_queue=[]#hàng đợi các hành động
        self.is_animating=False
        self.cell={}#lưu các ô
        self.text={}

        #cấu hình giao diện
        self.frame_left=tk.Frame(root)#tạo nút
        self.frame_left.pack(side=tk.LEFT, padx=20, pady=20)

        self.frame_right=tk.Frame(root)
        self.frame_right.pack(side=tk.RIGHT, fill=tk.Y, padx=20, pady=20)

        #tạo canvas
        self.canvas = tk.Canvas(self.frame_left, width=self.c * self.cell_size, 
                               height=self.r * self.cell_size, bg="white")
        
        self.canvas.pack()
        self.setup_ui()
        self.draw_grid()
    
    #tạo giao diện 
    def setup_ui(self):
        tk.Label(self.frame_right, text='THÔNG TIN ROBOT', font=('Arial', 12, 'bold')).pack(pady=5)
        style={'width':25, 'height':2, 'bg':'#4CAF50', 'font':('Arial', 9)}
        tk.Button(self.frame_right, text='1. chạy 1 robot', command=self.run_1_robot, **style).pack(pady=5)#tạo nút
        tk.Button(self.frame_right, text='2. hai robot chạy độc lập', command=self.run_2_robot, **style).pack(pady=5)
        tk.Button(self.frame_right, text='3. game 2 người', command=self.game_2_cotrol, **style).pack(pady=5)
        tk.Button(self.frame_right, text='4. phân tích biểu đồ nhiệt', command=self.run_heatmap_analysis, **style).pack(pady=5)
        tk.Button(self.frame_right, text='5. so sánh bfs và dfs', command=self.run_compare_algorit, **style).pack(pady=5)
        tk.Button(self.frame_right, text='làm mới matrix', command=self.draw_grid, width=25, fg='red').pack(pady=10)
        #tk.Button(self.frame_right, text='thoát', command=self.game_over).pack(pady=5, **style)

        self.status_text=tk.Text(self.frame_left, height=20, width=40, font=('Arial', 10))
        self.status_text.pack(pady=20)
    
    #hiển thị thông tin
    def log(self, msg):
        self.status_text.insert(tk.END, msg+'\n')
        self.status_text.see(tk.END)

    #vẽ ma trận
    def draw_grid(self):
        self.canvas.delete('all')#xóa hết các đối tượng trên canvas (làm mới matrix)
        self.animation_queue.clear()#xóa hết all
        self.is_animating=False
        self.cell={}
        self.text={}
        for r in range(self.r):#vẽ tất cả các ô
            for c in range(self.c):
                x1,y1=c*self.cell_size, r*self.cell_size#tọa độ góc trên bên trái
                x2,y2=x1+self.cell_size, y1+self.cell_size#tọa độ góc dưới bên phải
                rect=self.canvas.create_rectangle(x1,y1,x2,y2, fill='white', outline='black')#tạo hình chữ nhật
                val=self.grid[r][c]
                txt=self.canvas.create_text(x1+self.cell_size/2, y1+self.cell_size/2, text=val)#tạo số
                self.cell[(r, c)]=rect#lưu trữ hcn
                self.text[(r, c)]=txt#lưu trữ số
    
    #xử lý sinh động
    def animate(self):
        if not self.animation_queue:
            self.is_animating=False
            return
        r, c, color, msg=self.animation_queue.pop(0)
        current_fill=self.canvas.itemcget(self.cell[(r, c)], 'fill')#lấy màu hiện tại của ô
        if current_fill=='white' and current_fill !=color:
            final_color='red'#màu của ô khi robot đi qua
        else:
            final_color=color
        self.canvas.itemconfig(self.cell[(r,c)], fill=final_color)#thay đổi màu của ô
        if msg: self.log(msg)#hiển thị thông tin
        self.root.after(100, self.animate)#tạo độ trễ 1000s
    #dfs
    def dfs_logic(self, grid, robot):
        direction=[(-1,0), (1,0), (0,1), (0,-1)]#hướng đi
        max_value=-1
        next_node=None
        for dr, dc in direction:#duyệt qua tất cả các hướng
            nr=robot.r+dr#tạo tọa độ x mới
            nc=robot.c+dc#tọa độ y mới
            if 0<=nr<self.r and 0<=nc<self.c and (nr, nc) not in robot.visited:#kiểm tra tọa độ mới có hợp lệ
                if grid[nr][nc]>0 and grid[nr][nc]>max_value:
                    max_value=grid[nr][nc]
                    next_node=(nr,nc)
        if next_node:
            robot.add_path(next_node[0], next_node[1], max_value)
            self.dfs_logic(grid, robot)#lặp lại khi tìm thấy đường
    #bfs mở rộng để so sánh
    def bfs_logic(self, grid, robot):
        from collections import deque
        queue=deque([(robot.r, robot.c)])
        while queue:
            current_r, current_c=queue.popleft()
            direction=[(-1,0), (1,0), (0,1), (0,-1)]
            for dr, dc in direction:
                nr,nc=current_r+dr, current_c+dc
                if 0<=nr<self.r and 0<=nc<self.c and (nr,nc) not in robot.visited:
                    if grid[nr][nc]>0:
                        robot.add_path(nr,nc, grid[nr][nc])
                        queue.append((nr,nc))
    #tạo 1 robot
    def run_1_robot(self):
        self.is_animating=True
        self.draw_grid()
        robot=Robot('r1', 0, 0)#tạo robot 1  
        robot.add_path(0, 0, self.grid[0][0])#thêm đường đi 
        self.dfs_logic(self.grid, robot)
        for r, c, v in robot.path: self.animation_queue.append((r,c, 'red', f'r1 lấy: {v}'))#thay đổi màu của ô
        self.is_animating=True
        self.animate()
    #tạo 2 robot độc lập
    def run_2_robot(self):
        self.is_animating=True
        self.draw_grid()
        robot1=Robot('r1', 0, 0)#tạo robot 1
        robot1.add_path(0,0,self.grid[0][0])
        robot2=Robot('r2', self.r-1, self.c-1)#tạo robot 2
        robot2.add_path(self.r-1, self.c-1, self.grid[self.r-1][self.c-1])#
        self.dfs_logic(self.grid, robot1)
        self.dfs_logic(self.grid, robot2)

        for r, c, v in robot1.path: self.animation_queue.append((r, c, 'red', None))#thay đổi màu của ô robot 1
        for r, c, v in robot2.path: self.animation_queue.append((r, c, 'blue', None))
        
        self.log(f'r1: {robot1.core} | r2: {robot2.core}')#hiển thị tổng điểm của 2 robot
        self.is_animating=True
        self.animate()
    
    #tạo game 2 người
    def game_2_cotrol(self):
        if self.is_animating: return#kiểm tra animation có chạy không 
        self.draw_grid()
        robot1=Robot('p1', 0 ,0)#tạo người chơi 1
        robot2=Robot('p2', self.r-1, self.c-1)#tạo người chơi 2
        visited={(0,0), (self.r-1, self.c-1)}#đánh dấu ô đã đi qua
        robot1.add_path(0,0, self.grid[0][0])
        robot2.add_path(self.r-1, self.c-1, self.grid[self.r-1][self.c-1])#thêm đường đi
        self.animation_queue.append((0,0, 'red', None))#thay đổi màu của robot
        self.animation_queue.append((self.r-1, self.c-1, 'blue', None))

        #duyệt tìm đường đi
        for i in range(self.r*self.c):
            move=False
            for robot, color in [(robot1, 'red'), (robot2, 'blue')]:#lần lượt tạo cho robot 1, robot 2
                max_value=-1
                best=None
                #duyệt tất cả các đường đi 
                for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:#duyệt 4 hướng 
                    nr=robot.r+dx
                    nc=robot.c+dy
                    if (0<=nr<self.r and 0<=nc<self.c and (nr, nc) not in visited):#nếu tọa độ mới nhỏ hơn tọa độ độ hiện tại
                        if self.grid[nr][nc]>max_value:#hoán vị
                            max_value=self.grid[nr][nc]
                            best=(nr, nc)
                if best:#nếu best có giá trị
                    robot.r, robot.c=best#gán giá trị best cho robot
                    visited.add(best)#cập nhật lại best
                    move=True
                    self.animation_queue.append((best[0], best[1], c, f'{robot.name} -> {max_value}'))#hiển thị thông tin
            if not move: break#nếu ko có hướng đi thì thoát
        self.is_animating=True
        self.animate()
    #bài toán mở rộng phân thích thống kê
    def run_heatmap_analysis(self):
        if self.is_animating: return 
        self.freq_map=[]
        self.max_freq=0
        self.draw_grid()
        self.log("đang chạy mô phỏng với 20 robot ngẫu nhiên")

        #khởi tạo ma trận tầng suất
        for i in range(self.r):
            freq=[]
            for j in range(self.c):
                freq.append(0)
            self.freq_map.append(freq)
        number=20#tổng số robot
        #khởi tạo ngẫu nhiên các robot
        for i in range(number):
            sr, sc=random.randint(0, self.r-1), random.randint(0, self.c-1)#tạo tọa độ ngẫu nhiên 
            if self.grid[sr][sc]<=0: continue#chỉ mô phỏng khi giá trị > 0
            robot=Robot(f'sim', sr, sc)#tạo robot mô phỏng
            robot.add_path(sr, sc, self.grid[sr][sc])#
            self.dfs_logic(self.grid, robot)#gọi hàm tìm đường đi 

            for r, c, v in robot.path: self.freq_map[r][c]+=1#ghi nhận các ô robot đã đi qua 
        
        self.max_freq=0
        for r in range(self.r):
            self.max_freq=max(self.max_freq, max(self.freq_map[r]))#tìm tần suất tối đa
        if self.max_freq==0: self.max_freq=1#nếu không có ô nào robot đi qua thì max=1
        
        #hiển thị heatmap
        self.log(f'Tần suất tối đa: {self.max_freq} lượt đi qua')
        for r in range(self.r):
            for c in range(self.c):
                intensity=int((self.freq_map[r][c]/self.max_freq)*255)#tính sắc độ của ô 
                color=f'#ff{255-intensity:02x}{255-intensity:02x}'#tạo màu hex từ trắng sang đỏ
                self.canvas.itemconfig(self.cell[(r,c)], fill=color)#thay đổi màu của ô
                self.canvas.itemconfig(self.text[(r,c)], text=f'{self.freq_map[r][c]}')#cập nhật lại số trên ô
        self.log('Hoàn thành phân tích heatmap')
    #mở rộng so sánh các thuật toán
    def run_compare_algorit(self):
        self.draw_grid()
        self.log('So sánh thuật toán DFS - BFS')

        robot_dfs=Robot('DFS', 0, 0)
        robot_dfs.add_path(0,0, self.grid[0][0])
        self.dfs_logic(self.grid, robot_dfs)

        robot_bfs=Robot('BFS', 0, 0)
        robot_bfs.add_path(0,0,self.grid[0][0])
        self.bfs_logic(self.grid, robot_bfs)

        self.log(f'DFS: đi qua {len(robot_dfs.path)} ô | tổng điểm {robot_dfs.core}')
        self.log(f'BFS: đi qua {len(robot_bfs.path)} ô | tổng điểm {robot_bfs.core}')
        for r, c, v in robot_dfs.path: self.animation_queue.append((r,c, 'red', 'DFS'))
        for r, c, v in robot_bfs.path: self.animation_queue.append((r,c, 'blue', 'BFS'))
        self.is_animating=True
        self.animate()
if __name__=='__main__':

    r, c, grid=read_input('Input.txt')
    root=tk.Tk()
    app=App(root, grid, r, c)
    root.mainloop()
    
