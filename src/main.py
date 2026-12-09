import tkinter as tk 
from src.GUI.ga_view import GAView 

def main():
    root = tk.Tk()
    root.title("Graph Coloring")
    root.geometry("900x560")

    GAView(root).pack(fill = "both" , expand=True)

    root.mainloop()


if __name__ == "__main__":
    main()