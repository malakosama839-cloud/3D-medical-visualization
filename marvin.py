import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import subprocess
import sys

class MedicalVisualizationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Super Visualizer")
        self.root.geometry("1000x750")
        self.root.configure(bg="#0A1628")
        self.root.resizable(False, False)
        
        # Load configuration
        self.config = self.load_config()
        
        # Center window on screen
        self.center_window()
        
        # Custom style
        self.setup_styles()
        
        # Anatomical systems for cycling
        self.anatomical_systems = [
            "Nervous System",
            "Cardiovascular System",
            "Musculoskeletal System",
            "Mouth/Dental"
        ]
        self.current_system_index = 0
        
        # Create UI
        self.create_widgets()
        
        # Start cycling through anatomical systems
        self.cycle_anatomical_system()
    
    def load_config(self):
        """Load configuration from JSON file"""
        if os.path.exists('visualizer_config.json'):
            try:
                with open('visualizer_config.json', 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
        
        # Return default empty config
        return {
            "exe_files": {
                "focus_navigation": "",
                "fly_through": "",
                "moving_illustrations": ""
            },
            "nifti_files": {
                "nervous_system": "",
                "cardiovascular_system": "",
                "musculoskeletal_system": "",
                "mouth_dental": ""
            },
            "python_scripts": {
                "curved_mpr": ""
            }
        }
        
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure combobox style
        style.configure(
            'Medical.TCombobox',
            fieldbackground='#1E3A5F',
            background='#2A5280',
            foreground='#00D9FF',
            arrowcolor='#00D9FF',
            borderwidth=2,
            relief='flat'
        )
        
        style.map('Medical.TCombobox',
                  fieldbackground=[('readonly', '#1E3A5F')],
                  foreground=[('readonly', '#00D9FF')],
                  selectbackground=[('readonly', '#2A5280')],
                  selectforeground=[('readonly', '#00D9FF')])
    
    def create_info_button(self, parent):
        """Create the circular info button"""
        info_btn_canvas = tk.Canvas(
            parent, 
            width=50, 
            height=50, 
            bg="#0A1628", 
            highlightthickness=0,
            cursor="hand2"
        )
        
        # Draw outer circle
        info_btn_canvas.create_oval(5, 5, 45, 45, outline="#00D9FF", width=3)
        
        # Draw three horizontal lines (menu icon)
        info_btn_canvas.create_line(15, 18, 35, 18, fill="#00D9FF", width=2)
        info_btn_canvas.create_line(15, 25, 35, 25, fill="#00D9FF", width=2)
        info_btn_canvas.create_line(15, 32, 35, 32, fill="#00D9FF", width=2)
        
        # Bind click event
        info_btn_canvas.bind("<Button-1>", lambda e: self.show_info())
        
        return info_btn_canvas
    
    def show_info(self):
        """Show team information"""
        messagebox.showinfo(
            "Super Visualiser",
            "SUPER VISUALISER\n\n"
            "Made by:\n\n"
            "• lord/Marvin Ehab\n"
            
        )
    
    def cycle_anatomical_system(self):
        """Automatically cycle through anatomical systems"""
        current_system = self.anatomical_systems[self.current_system_index]
        self.draw_organ(current_system)
        self.system_name_label.config(text=current_system)
        
        # Move to next system
        self.current_system_index = (self.current_system_index + 1) % len(self.anatomical_systems)
        
        # Schedule next cycle (every 2 seconds)
        self.root.after(2000, self.cycle_anatomical_system)
         
    def create_widgets(self):
        # Main Container
        main_container = tk.Frame(self.root, bg="#0A1628")
        main_container.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)
        
        # Header with Icon and Info Button
        header_frame = tk.Frame(main_container, bg="#0A1628")
        header_frame.pack(pady=(0, 30), fill=tk.X)
        
        # Left side - Title
        left_header = tk.Frame(header_frame, bg="#0A1628")
        left_header.pack(side=tk.LEFT)
        
        title_frame = tk.Frame(left_header, bg="#0A1628")
        title_frame.pack(side=tk.LEFT)
        
        title_label = tk.Label(
            title_frame,
            text="SUPER VISUALIZER",
            font=("Arial", 26, "bold"),
            fg="#FFFFFF",
            bg="#0A1628"
        )
        title_label.pack(anchor=tk.W)
        
        # Right side - Info Button
        right_header = tk.Frame(header_frame, bg="#0A1628")
        right_header.pack(side=tk.RIGHT)
        
        info_button = self.create_info_button(right_header)
        info_button.pack()
        
        # Info bar
        info_frame = tk.Frame(main_container, bg="#1E3A5F", height=50)
        info_frame.pack(fill=tk.X, pady=(0, 20))
        info_frame.pack_propagate(False)
        
        info_label = tk.Label(
            info_frame,
            text="⚡ Advanced 3D Medical Visualization Platform",
            font=("Arial", 11, "bold"),
            fg="#00D9FF",
            bg="#1E3A5F"
        )
        info_label.pack(expand=True)
        
        # Selection Panel with glow effect
        selection_outer = tk.Frame(main_container, bg="#00D9FF", padx=2, pady=2)
        selection_outer.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        selection_frame = tk.Frame(selection_outer, bg="#0F2744")
        selection_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- Split selection_frame into left and right panels ---
        
        # --- Left Panel (for controls) ---
        left_panel = tk.Frame(selection_frame, bg="#0F2744")
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # 1. Visualization Method
        self.create_selection_section(
            left_panel,
            "SELECT VISUALIZATION METHOD",
            ["Surface Rendering", "Clipping Planes", "Curved MPR (Multi-Planar Reconstruction)"],
            0
        )
        
        # OR separator
        or_frame = tk.Frame(left_panel, bg="#0F2744")
        or_frame.pack(fill=tk.X, pady=20)
        
        or_label = tk.Label(
            or_frame,
            text="━━━━━━━━━━━━━━ OR ━━━━━━━━━━━━━━",
            font=("Arial", 12, "bold"),
            fg="#00FF88",
            bg="#0F2744"
        )
        or_label.pack()
        
        # 2. Navigation Method
        self.create_selection_section(
            left_panel,
            "SELECT NAVIGATION METHOD",
            ["Focus Navigation", "Moving Stuff Illustration", "Fly-Through Navigation"],
            1
        )
        # --- End Left Panel ---

        # --- Right Panel (for cartoon visualization) ---
        right_panel = tk.Frame(selection_frame, bg="#0F2744", width=250)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_panel.pack_propagate(False)
        
        # System name label
        self.system_name_label = tk.Label(
            right_panel,
            text="",
            font=("Arial", 12, "bold"),
            fg="#00D9FF",
            bg="#0F2744"
        )
        self.system_name_label.pack(pady=(20, 10))

        self.organ_canvas = tk.Canvas(
            right_panel,
            width=200,
            height=200,
            bg="#0F2744",
            highlightthickness=0
        )
        self.organ_canvas.pack(pady=15)
        # --- End Right Panel ---
        
        # Buttons Frame
        button_frame = tk.Frame(main_container, bg="#0A1628")
        button_frame.pack(pady=20)
        
        self.visualize_btn = tk.Button(
            button_frame,
            text="⚡ GENERATE VISUALIZATION",
            font=("Arial", 13, "bold"),
            bg="#1E3A5F",
            fg="#6B7280",
            padx=35,
            pady=15,
            cursor="hand2",
            state=tk.DISABLED,
            command=self.generate_visualization,
            relief=tk.FLAT,
            borderwidth=0
        )
        self.visualize_btn.pack(side=tk.LEFT, padx=10)
        
        reset_btn = tk.Button(
            button_frame,
            text="↺ RESET",
            font=("Arial", 12, "bold"),
            bg="#2A5280",
            fg="#00D9FF",
            padx=30,
            pady=15,
            cursor="hand2",
            command=self.reset_selection,
            relief=tk.FLAT,
            borderwidth=0
        )
        reset_btn.pack(side=tk.LEFT, padx=10)
        
        # Result Panel
        self.result_outer = tk.Frame(main_container, bg="#00FF88", padx=2, pady=2)
        
        self.result_frame = tk.Frame(self.result_outer, bg="#0F2744")
        self.result_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        self.result_label = tk.Label(
            self.result_frame,
            text="",
            font=("Arial", 11, "bold"),
            fg="#00FF88",
            bg="#0F2744",
            justify=tk.LEFT,
            padx=25,
            pady=20
        )
        self.result_label.pack(fill=tk.BOTH, expand=True)
            
    def create_selection_section(self, parent, title, values, section_num):
        section_frame = tk.Frame(parent, bg="#0F2744")
        section_frame.pack(fill=tk.X, padx=30, pady=15)
        
        # Title with line
        title_container = tk.Frame(section_frame, bg="#0F2744")
        title_container.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(
            title_container,
            text=title,
            font=("Arial", 11, "bold"),
            fg="#00D9FF",
            bg="#0F2744"
        )
        title_label.pack(side=tk.LEFT)
        
        line = tk.Frame(title_container, bg="#2A5280", height=2)
        line.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        
        # Combobox
        var = tk.StringVar()
        combo = ttk.Combobox(
            section_frame,
            textvariable=var,
            font=("Arial", 11),
            state="readonly",
            style='Medical.TCombobox'
        )
        combo['values'] = values
        combo.pack(fill=tk.X, expand=True)
        combo.bind('<<ComboboxSelected>>', self.on_selection_change)
        
        # Store references
        if section_num == 0:
            self.visualization_var = var
            self.visualization_combo = combo
        else:
            self.navigation_var = var
            self.navigation_combo = combo
    
    def on_selection_change(self, event=None):
        # Get current selections
        visualization = self.visualization_var.get()
        navigation = self.navigation_var.get()
        
        # If visualization is selected, clear navigation and vice versa
        if event:
            if event.widget == self.visualization_combo and visualization:
                self.navigation_var.set("")
            elif event.widget == self.navigation_combo and navigation:
                self.visualization_var.set("")
        
        # Enable visualize button only if ONE selection is made (either visualization OR navigation)
        if (visualization and not navigation) or (navigation and not visualization):
            self.visualize_btn.config(
                state=tk.NORMAL, 
                bg="#00D9FF", 
                fg="#0A1628",
                activebackground="#00FF88"
            )
        else:
            self.visualize_btn.config(
                state=tk.DISABLED, 
                bg="#1E3A5F", 
                fg="#6B7280"
            )

    def draw_organ(self, system_name):
        """Draws a cartoon representation of the selected organ system"""
        self.organ_canvas.delete("all")
        
        # Center coordinates for 200x200 canvas
        cx, cy = 100, 100

        if system_name == "Nervous System":
            # Draw a pink brain
            self.organ_canvas.create_oval(cx-50, cy-30, cx+50, cy+30, fill="#FFC0CB", outline="#FF69B4", width=3)
            self.organ_canvas.create_line(cx-30, cy-20, cx, cy, cx+30, cy-20, smooth=True, fill="#FF69B4", width=2)
            self.organ_canvas.create_line(cx-40, cy+15, cx-10, cy+20, cx+40, cy+15, smooth=True, fill="#FF69B4", width=2)
        
        elif system_name == "Cardiovascular System":
            # Draw a red heart
            points = [cx, cy-30, cx+25, cy-45, cx+35, cy-20, cx, cy+45, cx-35, cy-20, cx-25, cy-45]
            self.organ_canvas.create_polygon(points, fill="#FF4136", outline="#DC143C", width=3)

        elif system_name == "Musculoskeletal System":
            # Draw a white bone
            self.organ_canvas.create_oval(cx-40, cy-20, cx-10, cy+20, fill="#FFFFFF", outline="#DDDDDD", width=3)
            self.organ_canvas.create_oval(cx+10, cy-20, cx+40, cy+20, fill="#FFFFFF", outline="#DDDDDD", width=3)
            self.organ_canvas.create_rectangle(cx-25, cy-15, cx+25, cy+15, fill="#FFFFFF", outline="#DDDDDD", width=2)
            
        elif system_name == "Mouth/Dental":
            # Draw a white tooth
            points = [cx-25, cy-15, cx-20, cy-30, cx+20, cy-30, cx+25, cy-15,
                      cx+15, cy, cx+20, cy+25, cx-20, cy+25, cx-15, cy]
            self.organ_canvas.create_polygon(points, fill="#FFFFF0", outline="#DDDDDD", width=3)

    def get_anatomical_system_key(self, system_name):
        """Convert display name to config key"""
        mapping = {
            "Nervous System": "nervous_system",
            "Cardiovascular System": "cardiovascular_system",
            "Musculoskeletal System": "musculoskeletal_system",
            "Mouth/Dental": "mouth_dental"
        }
        return mapping.get(system_name, "")

    def show_system_selector(self):
        """Show popup dialog to select anatomical system"""
        # Create popup window
        popup = tk.Toplevel(self.root)
        popup.title("Select Anatomical System")
        popup.geometry("500x400")
        popup.configure(bg="#0A1628")
        popup.resizable(False, False)
        
        # Center popup
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (500 // 2)
        y = (popup.winfo_screenheight() // 2) - (400 // 2)
        popup.geometry(f'500x400+{x}+{y}')
        
        # Make it modal
        popup.transient(self.root)
        popup.grab_set()
        
        # Title
        title_label = tk.Label(
            popup,
            text="🔬 SELECT ANATOMICAL SYSTEM",
            font=("Arial", 18, "bold"),
            fg="#00D9FF",
            bg="#0A1628"
        )
        title_label.pack(pady=(30, 20))
        
        subtitle_label = tk.Label(
            popup,
            text="Choose which anatomical system to visualize:",
            font=("Arial", 10),
            fg="#FFFFFF",
            bg="#0A1628"
        )
        subtitle_label.pack(pady=(0, 30))
        
        # System selection buttons
        selected_system = tk.StringVar()
        
        for system in self.anatomical_systems:
            btn_frame = tk.Frame(popup, bg="#0A1628")
            btn_frame.pack(pady=8, padx=40, fill=tk.X)
            
            btn = tk.Button(
                btn_frame,
                text=f"  {system}",
                font=("Arial", 12, "bold"),
                bg="#1E3A5F",
                fg="#00D9FF",
                padx=20,
                pady=15,
                cursor="hand2",
                relief=tk.FLAT,
                anchor=tk.W,
                command=lambda s=system: [selected_system.set(s), popup.destroy()]
            )
            btn.pack(fill=tk.X)
            
            # Hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#2A5280"))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#1E3A5F"))
        
        # Cancel button
        cancel_btn = tk.Button(
            popup,
            text="✕ CANCEL",
            font=("Arial", 11, "bold"),
            bg="#5A3A3A",
            fg="#FF6B6B",
            padx=20,
            pady=10,
            cursor="hand2",
            relief=tk.FLAT,
            command=popup.destroy
        )
        cancel_btn.pack(pady=(20, 30))
        
        # Wait for user selection
        self.root.wait_window(popup)
        
        return selected_system.get() if selected_system.get() else None

    def generate_visualization(self):
        visualization = self.visualization_var.get()
        navigation = self.navigation_var.get()
        
        # Determine which method was selected
        method = visualization if visualization else navigation
        method_type = "Visualization" if visualization else "Navigation"
        
        # If visualization method, show system selector popup
        if method_type == "Visualization":
            selected_system = self.show_system_selector()
            if not selected_system:
                return  # User cancelled
            anatomical = selected_system
        else:
            # For navigation, don't show system name in result
            anatomical = None
        
        # Update result panel
        if anatomical:
            result_text = (
                f"✓ VISUALIZATION READY\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"System: {anatomical}\n"
                f"{method_type} Method: {method}"
            )
        else:
            result_text = (
                f"✓ NAVIGATION READY\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"Navigation Method: {method}"
            )
        
        self.result_label.config(text=result_text)
        self.result_outer.pack(fill=tk.X, pady=(10, 0))
        
        # Call your visualization function here
        self.start_3d_visualization(anatomical, method, method_type)
    
    def start_3d_visualization(self, anatomical, method, method_type):
        """
        Launch the appropriate visualization based on selection
        """
        if anatomical:
            system_key = self.get_anatomical_system_key(anatomical)
            nifti_path = self.config["nifti_files"].get(system_key, "")
        else:
            system_key = None
            nifti_path = None
        
        try:
            if method_type == "Visualization":
                # Handle visualization methods
                if method == "Surface Rendering":
                    if nifti_path and os.path.exists(nifti_path):
                        # Launch embedded viewer with surface rendering mode
                        subprocess.Popen([sys.executable, "surface_clipping_viewer.py", nifti_path, "surface"])
                        messagebox.showinfo("Launched", f"Surface Rendering opened for {anatomical}")
                    else:
                        messagebox.showwarning("No NIfTI File", f"No NIfTI file configured for {anatomical}.\nPlease configure it in the Configuration GUI.")
                
                elif method == "Clipping Planes":
                    if nifti_path and os.path.exists(nifti_path):
                        # Launch embedded viewer with clipping planes mode
                        subprocess.Popen([sys.executable, "surface_clipping_viewer.py", nifti_path, "clipping"])
                        messagebox.showinfo("Launched", f"Clipping Planes opened for {anatomical}")
                    else:
                        messagebox.showwarning("No NIfTI File", f"No NIfTI file configured for {anatomical}.\nPlease configure it in the Configuration GUI.")
                
                elif method == "Curved MPR (Multi-Planar Reconstruction)":
                    if nifti_path and os.path.exists(nifti_path):
                        # Launch embedded curved MPR viewer
                        subprocess.Popen([sys.executable, "curved_mpr_viewer.py", nifti_path])
                        messagebox.showinfo("Launched", f"Curved MPR opened for {anatomical}")
                    else:
                        messagebox.showwarning("No NIfTI File", f"No NIfTI file configured for {anatomical}.\nPlease configure it in the Configuration GUI.")
            
            else:  # Navigation methods
                if method == "Focus Navigation":
                    exe_path = self.config["exe_files"]["focus_navigation"]
                    if exe_path and os.path.exists(exe_path):
                        subprocess.Popen([exe_path])
                        messagebox.showinfo("Launched", "Focus Navigation opened")
                    else:
                        messagebox.showwarning("Not Configured", "Focus Navigation executable not configured.\nPlease set it in the configuration GUI.")
                
                elif method == "Moving Stuff Illustration":
                    exe_path = self.config["exe_files"]["moving_illustrations"]
                    if exe_path and os.path.exists(exe_path):
                        subprocess.Popen([exe_path])
                        messagebox.showinfo("Launched", "Moving Stuff Illustration opened")
                    else:
                        messagebox.showwarning("Not Configured", "Moving Stuff Illustration executable not configured.\nPlease set it in the configuration GUI.")
                
                elif method == "Fly-Through Navigation":
                    exe_path = self.config["exe_files"]["fly_through"]
                    if exe_path and os.path.exists(exe_path):
                        subprocess.Popen([exe_path])
                        messagebox.showinfo("Launched", "Fly-Through Navigation opened")
                    else:
                        messagebox.showwarning("Not Configured", "Fly-Through Navigation executable not configured.\nPlease set it in the configuration GUI.")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch visualization:\n{str(e)}")
    
    def reset_selection(self):
        if hasattr(self, 'organ_canvas'):
            self.organ_canvas.delete("all")
        
        self.visualization_var.set("")
        self.navigation_var.set("")
        self.result_outer.pack_forget()
        self.visualize_btn.config(
            state=tk.DISABLED, 
            bg="#1E3A5F", 
            fg="#6B7280"
        )

if __name__ == "__main__":
    root = tk.Tk()
    app = MedicalVisualizationGUI(root)
    root.mainloop()