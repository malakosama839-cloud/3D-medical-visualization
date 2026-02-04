import tkinter as tk
import config_gui

if __name__ == "__main__":
    root = tk.Tk()
    app = config_gui.ConfigurationGUI(root)
    root.mainloop()