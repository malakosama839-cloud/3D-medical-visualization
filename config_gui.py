import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
import os

class ConfigurationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Super Visualizer - Configuration")
        self.root.geometry("900x800")
        self.root.configure(bg="#0A1628")
        self.root.resizable(False, False)
        
        # Configuration data structure
        self.config = {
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
        
        # Load existing config if available
        self.load_config()
        
        # Center window on screen
        self.center_window()
        
        # Custom style
        self.setup_styles()
        
        # Create UI
        self.create_widgets()
        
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
        
        # Configure entry style
        style.configure(
            'Medical.TEntry',
            fieldbackground='#1E3A5F',
            foreground='#00D9FF',
            borderwidth=2
        )
    
    def load_config(self):
        """Load configuration from JSON file if it exists"""
        if os.path.exists('visualizer_config.json'):
            try:
                with open('visualizer_config.json', 'r') as f:
                    saved_config = json.load(f)
                    # Update config with saved values
                    self.config.update(saved_config)
            except Exception as e:
                print(f"Error loading config: {e}")
    
    def save_config(self):
        """Save configuration to JSON file"""
        try:
            with open('visualizer_config.json', 'w') as f:
                json.dump(self.config, f, indent=4)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save configuration:\n{e}")
            return False
    
    def create_widgets(self):
        # Main Container
        main_container = tk.Frame(self.root, bg="#0A1628")
        main_container.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)
        
        # Header
        header_frame = tk.Frame(main_container, bg="#0A1628")
        header_frame.pack(pady=(0, 20), fill=tk.X)
        
        title_label = tk.Label(
            header_frame,
            text="⚙️ SUPER VISUALIZER CONFIGURATION",
            font=("Arial", 24, "bold"),
            fg="#FFFFFF",
            bg="#0A1628"
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            header_frame,
            text="Configure paths for executables, Python scripts, and NIfTI files",
            font=("Arial", 10),
            fg="#00D9FF",
            bg="#0A1628"
        )
        subtitle_label.pack(pady=(5, 0))
        
        # Scrollable frame container
        canvas_container = tk.Frame(main_container, bg="#0A1628")
        canvas_container.pack(fill=tk.BOTH, expand=True)
        
        # Create canvas with scrollbar
        canvas = tk.Canvas(canvas_container, bg="#0A1628", highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#0A1628")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # ===== PYTHON SCRIPTS SECTION =====
        self.create_section_header(scrollable_frame, "🐍 PYTHON SCRIPTS")
        
        python_frame = self.create_section_frame(scrollable_frame)
        
        # Note about embedded viewer
        embedded_note = tk.Label(
            python_frame,
            text="✓ Surface Rendering & Clipping Planes: Built-in (embedded)",
            font=("Arial", 9, "bold"),
            fg="#00FF88",
            bg="#0F2744",
            justify=tk.LEFT
        )
        embedded_note.pack(pady=10, padx=20, fill=tk.X)
        
        self.curved_mpr_entry = self.create_file_input(
            python_frame,
            "Curved MPR Script:",
            self.config["python_scripts"]["curved_mpr"],
            lambda: self.browse_file("python_scripts", "curved_mpr", [("Python Files", "*.py")])
        )
        
        # ===== EXECUTABLE FILES SECTION =====
        self.create_section_header(scrollable_frame, "💾 NAVIGATION EXECUTABLES")
        
        exe_frame = self.create_section_frame(scrollable_frame)
        
        self.focus_nav_entry = self.create_file_input(
            exe_frame,
            "Focus Navigation:",
            self.config["exe_files"]["focus_navigation"],
            lambda: self.browse_file("exe_files", "focus_navigation", [("Executable Files", "*.exe")])
        )
        
        self.fly_through_entry = self.create_file_input(
            exe_frame,
            "Fly-Through Navigation:",
            self.config["exe_files"]["fly_through"],
            lambda: self.browse_file("exe_files", "fly_through", [("Executable Files", "*.exe")])
        )
        
        self.moving_ill_entry = self.create_file_input(
            exe_frame,
            "Moving Stuff Illustration:",
            self.config["exe_files"]["moving_illustrations"],
            lambda: self.browse_file("exe_files", "moving_illustrations", [("Executable Files", "*.exe")])
        )
        
        # ===== NIFTI FILES SECTION =====
        self.create_section_header(scrollable_frame, "📁 NIFTI FILES")
        
        nifti_frame = self.create_section_frame(scrollable_frame)
        
        # Note about NIfTI files
        nifti_note = tk.Label(
            nifti_frame,
            text="Configure NIfTI files for each anatomical system.\n"
                 "You can test even without configuring all files.",
            font=("Arial", 9, "italic"),
            fg="#FFA500",
            bg="#0F2744",
            justify=tk.LEFT
        )
        nifti_note.pack(pady=10, padx=20, fill=tk.X)
        
        # NIfTI inputs (now enabled)
        self.nervous_entry = self.create_file_input(
            nifti_frame,
            "Nervous System:",
            self.config["nifti_files"]["nervous_system"],
            lambda: self.browse_file("nifti_files", "nervous_system", [("NIfTI Files", "*.nii *.nii.gz")]),
            enabled=True
        )
        
        self.cardio_entry = self.create_file_input(
            nifti_frame,
            "Cardiovascular System:",
            self.config["nifti_files"]["cardiovascular_system"],
            lambda: self.browse_file("nifti_files", "cardiovascular_system", [("NIfTI Files", "*.nii *.nii.gz")]),
            enabled=True
        )
        
        self.musculo_entry = self.create_file_input(
            nifti_frame,
            "Musculoskeletal System:",
            self.config["nifti_files"]["musculoskeletal_system"],
            lambda: self.browse_file("nifti_files", "musculoskeletal_system", [("NIfTI Files", "*.nii *.nii.gz")]),
            enabled=True
        )
        
        self.dental_entry = self.create_file_input(
            nifti_frame,
            "Mouth/Dental:",
            self.config["nifti_files"]["mouth_dental"],
            lambda: self.browse_file("nifti_files", "mouth_dental", [("NIfTI Files", "*.nii *.nii.gz")]),
            enabled=True
        )
        
        # ===== BUTTONS =====
        button_frame = tk.Frame(main_container, bg="#0A1628")
        button_frame.pack(pady=20, fill=tk.X)
        
        # Left side buttons
        left_buttons = tk.Frame(button_frame, bg="#0A1628")
        left_buttons.pack(side=tk.LEFT)
        
        save_btn = tk.Button(
            left_buttons,
            text="💾 SAVE CONFIGURATION",
            font=("Arial", 11, "bold"),
            bg="#2A5280",
            fg="#00D9FF",
            padx=25,
            pady=12,
            cursor="hand2",
            command=self.save_configuration,
            relief=tk.FLAT,
            borderwidth=0
        )
        save_btn.pack(side=tk.LEFT, padx=5)
        
        reset_btn = tk.Button(
            left_buttons,
            text="↺ RESET ALL",
            font=("Arial", 11, "bold"),
            bg="#5A3A3A",
            fg="#FF6B6B",
            padx=25,
            pady=12,
            cursor="hand2",
            command=self.reset_configuration,
            relief=tk.FLAT,
            borderwidth=0
        )
        reset_btn.pack(side=tk.LEFT, padx=5)
        
        # Right side button
        right_buttons = tk.Frame(button_frame, bg="#0A1628")
        right_buttons.pack(side=tk.RIGHT)
        
        launch_btn = tk.Button(
            right_buttons,
            text="🚀 LAUNCH VISUALIZER",
            font=("Arial", 13, "bold"),
            bg="#00D9FF",
            fg="#0A1628",
            padx=35,
            pady=12,
            cursor="hand2",
            command=self.launch_visualizer,
            relief=tk.FLAT,
            borderwidth=0
        )
        launch_btn.pack()
        
        # Status bar at bottom
        self.status_bar = tk.Label(
            main_container,
            text="Ready to configure",
            font=("Arial", 9),
            fg="#00D9FF",
            bg="#1E3A5F",
            anchor=tk.W,
            padx=10,
            pady=5
        )
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def create_section_header(self, parent, text):
        """Create a section header"""
        frame = tk.Frame(parent, bg="#0A1628")
        frame.pack(fill=tk.X, pady=(20, 10))
        
        label = tk.Label(
            frame,
            text=text,
            font=("Arial", 14, "bold"),
            fg="#00FF88",
            bg="#0A1628"
        )
        label.pack(side=tk.LEFT)
        
        line = tk.Frame(frame, bg="#00FF88", height=2)
        line.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
    
    def create_section_frame(self, parent):
        """Create a frame for a section"""
        outer = tk.Frame(parent, bg="#00D9FF", padx=2, pady=2)
        outer.pack(fill=tk.X, pady=(0, 10))
        
        inner = tk.Frame(outer, bg="#0F2744")
        inner.pack(fill=tk.X, padx=1, pady=1)
        
        return inner
    
    def create_file_input(self, parent, label_text, default_value, browse_command, enabled=True):
        """Create a file input row with label, entry, and browse button"""
        row_frame = tk.Frame(parent, bg="#0F2744")
        row_frame.pack(fill=tk.X, pady=8, padx=15)
        
        # Label
        label = tk.Label(
            row_frame,
            text=label_text,
            font=("Arial", 10, "bold"),
            fg="#00D9FF" if enabled else "#6B7280",
            bg="#0F2744",
            width=30,
            anchor=tk.W
        )
        label.pack(side=tk.LEFT, padx=(0, 10))
        
        # Entry
        entry_var = tk.StringVar(value=default_value)
        entry = tk.Entry(
            row_frame,
            textvariable=entry_var,
            font=("Arial", 9),
            bg="#1E3A5F" if enabled else "#0F2744",
            fg="#00D9FF" if enabled else "#6B7280",
            insertbackground="#00D9FF",
            relief=tk.FLAT,
            state="normal" if enabled else "disabled"
        )
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        # Browse button
        browse_btn = tk.Button(
            row_frame,
            text="📂 Browse",
            font=("Arial", 9, "bold"),
            bg="#2A5280" if enabled else "#1E3A5F",
            fg="#00D9FF" if enabled else "#6B7280",
            padx=15,
            pady=5,
            cursor="hand2" if enabled else "arrow",
            command=browse_command if enabled else None,
            relief=tk.FLAT,
            state="normal" if enabled else "disabled"
        )
        browse_btn.pack(side=tk.LEFT)
        
        return entry_var
    
    def browse_file(self, category, key, filetypes):
        """Open file browser dialog"""
        filename = filedialog.askopenfilename(
            title=f"Select {key.replace('_', ' ').title()}",
            filetypes=filetypes + [("All Files", "*.*")]
        )
        
        if filename:
            self.config[category][key] = filename
            
            # Update the corresponding entry
            if category == "exe_files":
                if key == "focus_navigation":
                    self.focus_nav_entry.set(filename)
                elif key == "fly_through":
                    self.fly_through_entry.set(filename)
                elif key == "moving_illustrations":
                    self.moving_ill_entry.set(filename)
            elif category == "python_scripts":
                if key == "curved_mpr":
                    self.curved_mpr_entry.set(filename)
            elif category == "nifti_files":
                if key == "nervous_system":
                    self.nervous_entry.set(filename)
                elif key == "cardiovascular_system":
                    self.cardio_entry.set(filename)
                elif key == "musculoskeletal_system":
                    self.musculo_entry.set(filename)
                elif key == "mouth_dental":
                    self.dental_entry.set(filename)
            
            self.update_status(f"Selected: {os.path.basename(filename)}")
    
    def save_configuration(self):
        """Save current configuration"""
        if self.save_config():
            self.update_status("✓ Configuration saved successfully!")
            messagebox.showinfo(
                "Success",
                "Configuration has been saved!\n\n"
                "You can now launch the visualizer or continue editing."
            )
    
    def reset_configuration(self):
        """Reset all configuration values"""
        if messagebox.askyesno(
            "Reset Configuration",
            "Are you sure you want to reset all configuration values?\n\n"
            "This will clear all paths but won't delete the saved configuration file."
        ):
            # Clear all entries
            self.curved_mpr_entry.set("")
            self.focus_nav_entry.set("")
            self.fly_through_entry.set("")
            self.moving_ill_entry.set("")
            self.nervous_entry.set("")
            self.cardio_entry.set("")
            self.musculo_entry.set("")
            self.dental_entry.set("")
            
            # Clear config dictionary
            self.config = {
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
            
            self.update_status("Configuration reset")
    
    def launch_visualizer(self):
        """Launch the main visualizer"""
        # Save configuration before launching
        if self.save_config():
            self.update_status("Launching visualizer...")
            
            # Close config window
            self.root.destroy()
            
            # Launch main visualizer
            import marvin
            root = tk.Tk()
            app = marvin.MedicalVisualizationGUI(root)
            root.mainloop()
    
    def update_status(self, message):
        """Update the status bar"""
        self.status_bar.config(text=message)
        self.root.update_idletasks()

if __name__ == "__main__":
    root = tk.Tk()
    app = ConfigurationGUI(root)
    root.mainloop()