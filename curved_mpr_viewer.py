import sys
import numpy as np
import nibabel as nib
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from scipy import ndimage
from scipy.interpolate import splprep, splev
import warnings
import pydicom
import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

warnings.filterwarnings('ignore')
plt.ion()


class CurvedMPRViewerGUI:
    def __init__(self, root, initial_file=None):
        self.root = root
        self.root.title("Curved MPR Viewer - Super Visualizer")
        self.root.geometry("1200x800")
        self.root.configure(bg="#0A1628")
        
        # Curved MPR engine
        self.viewer = None
        self.current_file = initial_file
        
        # Center window
        self.center_window()
        
        # Create UI
        self.create_gui()
        
        # Auto-load if file provided
        if initial_file and os.path.exists(initial_file):
            self.root.after(500, lambda: self.load_file(initial_file))
    
    def center_window(self):
        self.root.update_idletasks()
        width = 1200
        height = 800
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_gui(self):
        # Main container
        main_container = tk.Frame(self.root, bg="#0A1628")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # ===== HEADER =====
        header_frame = tk.Frame(main_container, bg="#0A1628")
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(
            header_frame,
            text="📐 CURVED MPR VIEWER",
            font=("Arial", 24, "bold"),
            fg="#00D9FF",
            bg="#0A1628"
        )
        title_label.pack(side=tk.LEFT)
        
        # Exit button in header
        exit_btn = tk.Button(
            header_frame,
            text="✕ EXIT",
            font=("Arial", 11, "bold"),
            bg="#5A3A3A",
            fg="#FF6B6B",
            padx=20,
            pady=8,
            cursor="hand2",
            relief=tk.FLAT,
            command=self.exit_application
        )
        exit_btn.pack(side=tk.RIGHT)
        
        # ===== CONTROL PANEL =====
        control_frame = tk.Frame(main_container, bg="#0F2744", padx=15, pady=15)
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        # File info section
        file_info_frame = tk.Frame(control_frame, bg="#0F2744")
        file_info_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(
            file_info_frame,
            text="📁 NIFTI FILE:",
            font=("Arial", 11, "bold"),
            fg="#00D9FF",
            bg="#0F2744"
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.file_label = tk.Label(
            file_info_frame,
            text="No file loaded",
            font=("Arial", 10),
            fg="#FFFFFF",
            bg="#1E3A5F",
            anchor=tk.W,
            padx=10,
            pady=5
        )
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        # Buttons row
        button_row = tk.Frame(control_frame, bg="#0F2744")
        button_row.pack(fill=tk.X)
        
        # Load/Change File button
        self.load_btn = tk.Button(
            button_row,
            text="📂 LOAD FILE" if not self.current_file else "🔄 CHANGE FILE",
            font=("Arial", 11, "bold"),
            bg="#2A5280",
            fg="#00D9FF",
            padx=20,
            pady=10,
            cursor="hand2",
            relief=tk.FLAT,
            command=self.browse_file
        )
        self.load_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Start Workflow button
        self.start_btn = tk.Button(
            button_row,
            text="▶ START CURVED MPR",
            font=("Arial", 11, "bold"),
            bg="#1E3A5F",
            fg="#6B7280",
            padx=20,
            pady=10,
            cursor="hand2",
            relief=tk.FLAT,
            state=tk.DISABLED,
            command=self.start_workflow
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Save button
        self.save_btn = tk.Button(
            button_row,
            text="💾 SAVE RESULT",
            font=("Arial", 11, "bold"),
            bg="#1E3A5F",
            fg="#6B7280",
            padx=20,
            pady=10,
            cursor="hand2",
            relief=tk.FLAT,
            state=tk.DISABLED,
            command=self.save_result
        )
        self.save_btn.pack(side=tk.LEFT)
        
        # ===== STATUS BAR =====
        self.status_label = tk.Label(
            control_frame,
            text="Ready - Load a NIfTI file to begin",
            font=("Arial", 9),
            fg="#00FF88",
            bg="#0F2744",
            anchor=tk.W,
            padx=10,
            pady=5
        )
        self.status_label.pack(fill=tk.X, pady=(15, 0))
        
        # ===== INFO PANEL =====
        info_outer = tk.Frame(main_container, bg="#00D9FF", padx=2, pady=2)
        info_outer.pack(fill=tk.BOTH, expand=True)
        
        info_frame = tk.Frame(info_outer, bg="#0F2744", padx=20, pady=20)
        info_frame.pack(fill=tk.BOTH, expand=True)
        
        # Info content
        self.info_text = tk.Text(
            info_frame,
            font=("Arial", 10),
            fg="#FFFFFF",
            bg="#1E3A5F",
            relief=tk.FLAT,
            wrap=tk.WORD,
            height=15,
            state=tk.DISABLED
        )
        self.info_text.pack(fill=tk.BOTH, expand=True)
        
        # Initial info message
        self.update_info_text("""
🔬 CURVED MPR WORKFLOW

This tool creates curved multi-planar reconstructions (MPR) - perfect for dental panoramic views.

📋 STEPS:
1. Load a NIfTI file using the "LOAD FILE" button
2. Click "START CURVED MPR" to begin the workflow
3. Click points along the curved path (e.g., dental arch)
4. Press Enter when done selecting points
5. View the generated curved reconstruction
6. Save the result using "SAVE RESULT" button

💡 TIPS:
• Select 5-10 points along the curve for best results
• Points should follow the anatomy you want to reconstruct
• For dental scans, trace along the dental arch
• The system will create a smooth path through your points

Ready to begin!
        """)
    
    def update_info_text(self, text):
        """Update the info text area"""
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, text)
        self.info_text.config(state=tk.DISABLED)
    
    def update_status(self, message, color="#00FF88"):
        """Update status bar"""
        self.status_label.config(text=message, fg=color)
        self.root.update_idletasks()
    
    def browse_file(self):
        """Browse for NIfTI file"""
        file_path = filedialog.askopenfilename(
            title="Select NIfTI File",
            filetypes=[
                ("NIfTI files", "*.nii *.nii.gz"),
                ("All files", "*.*")
            ],
            initialdir="."
        )
        
        if file_path:
            self.load_file(file_path)
    
    def load_file(self, file_path):
        """Load NIfTI file"""
        try:
            self.update_status(f"Loading {os.path.basename(file_path)}...", "#00D9FF")
            
            # Load file
            self.viewer = CurvedMPREngine(file_path)
            self.current_file = file_path
            
            # Update UI
            filename = os.path.basename(file_path)
            self.file_label.config(text=filename)
            self.load_btn.config(text="🔄 CHANGE FILE")
            
            # Enable start button
            self.start_btn.config(
                state=tk.NORMAL,
                bg="#00D9FF",
                fg="#0A1628"
            )
            
            # Update info
            shape = self.viewer.volume.shape
            vmin, vmax = self.viewer.volume.min(), self.viewer.volume.max()
            
            info_text = f"""
✅ FILE LOADED SUCCESSFULLY

📄 File: {filename}
📊 Dimensions: {shape[0]} x {shape[1]} x {shape[2]}
📈 Value Range: [{vmin:.2f}, {vmax:.2f}]
💾 Data Type: {self.viewer.volume.dtype}

Ready to start Curved MPR workflow!
Click "START CURVED MPR" to begin.
            """
            self.update_info_text(info_text)
            self.update_status(f"✓ Loaded: {filename}", "#00FF88")
            
        except Exception as e:
            self.update_status(f"✗ Error loading file", "#FF6B6B")
            messagebox.showerror("Load Error", f"Failed to load file:\n{str(e)}")
              
    def start_workflow(self):
        """Start the curved MPR workflow"""
        if not self.viewer:
            messagebox.showwarning("No File", "Please load a NIfTI file first")
            return
        
        try:
            self.update_status("Starting workflow...", "#00D9FF")
            self.update_info_text("""
🎯 PATH SELECTION IN PROGRESS

A new window will open showing an axial slice.

INSTRUCTIONS:
1. Click on the image to place points along your desired path
2. Points will appear as red circles with connecting lines
3. Add 5-10 points following the curve you want to reconstruct
4. Press ENTER when you're done selecting points

The window will close automatically after you press Enter.
            """)
            
            # Minimize main window during selection
            self.root.iconify()
            
            # Step 1: Select path
            self.update_status("Step 1/3: Select path points...", "#FFA500")
            self.viewer.select_path_interactive()
            
            # Restore main window
            self.root.deiconify()
            
            if len(self.viewer.path_points) < 2:
                self.update_status("✗ Need at least 2 points", "#FF6B6B")
                messagebox.showwarning("Insufficient Points", "Please select at least 2 points")
                return
            
            # Step 2: Create smooth path
            self.update_status("Step 2/3: Creating smooth path...", "#FFA500")
            self.update_info_text(f"""
✓ Path points selected: {len(self.viewer.path_points)}

Creating smooth curved path through points...
            """)
            self.root.update()
            
            self.viewer.create_curved_path(num_points=300)
            
            # Step 3: Extract MPR
            self.update_status("Step 3/3: Extracting curved MPR...", "#FFA500")
            self.update_info_text(f"""
✓ Path points selected: {len(self.viewer.path_points)}
✓ Smooth path created: {len(self.viewer.smooth_path)} interpolated points

Extracting curved multi-planar reconstruction...
This may take a moment...
            """)
            self.root.update()
            
            self.viewer.extract_curved_mpr(width=150, height=120, depth_steps=20)
            
            # Success!
            self.update_status("✓ Curved MPR completed successfully!", "#00FF88")
            
            # Enable save button
            self.save_btn.config(
                state=tk.NORMAL,
                bg="#00D9FF",
                fg="#0A1628"
            )
            
            # Update info
            recon_shape = self.viewer.curved_reconstruction.shape
            self.update_info_text(f"""
✅ CURVED MPR COMPLETED!

📊 Reconstruction Details:
• Path Points: {len(self.viewer.path_points)} selected
• Interpolated Points: {len(self.viewer.smooth_path)}
• Reconstruction Size: {recon_shape[0]} x {recon_shape[1]} pixels
• Value Range: [{self.viewer.curved_reconstruction.min():.2f}, {self.viewer.curved_reconstruction.max():.2f}]

🎉 SUCCESS!
The curved reconstruction has been generated.

Click "SAVE RESULT" to save the panoramic image,
or "START CURVED MPR" to create a new reconstruction.
            """)
            
            # Show results
            self.root.iconify()
            self.viewer.visualize_results()
            self.root.deiconify()
            
        except Exception as e:
            self.update_status("✗ Error during workflow", "#FF6B6B")
            messagebox.showerror("Workflow Error", f"An error occurred:\n{str(e)}")
            import traceback
            traceback.print_exc()
    
    def save_result(self):
        """Save the curved reconstruction"""
        if not self.viewer or self.viewer.curved_reconstruction is None:
            messagebox.showwarning("No Result", "No reconstruction to save")
            return
        
        try:
            # Open save dialog
            save_path = filedialog.asksaveasfilename(
                title="Save Curved MPR Reconstruction",
                defaultextension=".png",
                filetypes=[
                    ("PNG files", "*.png"),
                    ("JPEG files", "*.jpg"),
                    ("All files", "*.*")
                ],
                initialfile="curved_mpr_panorama.png"
            )
            
            if save_path:
                self.update_status("Saving reconstruction...", "#00D9FF")
                self.viewer.save_reconstruction(save_path)
                self.update_status(f"✓ Saved: {os.path.basename(save_path)}", "#00FF88")
                messagebox.showinfo("Saved", f"Reconstruction saved to:\n{save_path}")
        
        except Exception as e:
            self.update_status("✗ Error saving file", "#FF6B6B")
            messagebox.showerror("Save Error", f"Failed to save:\n{str(e)}")
    
    def exit_application(self):
        """Exit the application"""
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            plt.close('all')  # Close any matplotlib windows
            self.root.destroy()


# ===== CURVED MPR ENGINE (Core Logic) =====
class CurvedMPREngine:
    def __init__(self, file_path):
        """Initialize with a NIfTI file"""
        print(f"Loading file: {file_path}")
        
        if os.path.isdir(file_path):
            print("Detected DICOM folder. Loading DICOM series...")
            self.volume, self.affine = self._load_dicom_series(file_path)
        else:
            print("Loading NIfTI file...")
            self.nifti_img = nib.load(file_path)
            self.volume = self.nifti_img.get_fdata()
            self.affine = self.nifti_img.affine
        
        print(f"Volume shape: {self.volume.shape}")
        print(f"Volume range: [{self.volume.min():.2f}, {self.volume.max():.2f}]")
        
        self.current_slice = self.volume.shape[2] // 2
        self.path_points = []
        self.curved_reconstruction = None
        self.selection_done = False
        self.smooth_path = None
        self.tangents = None
    
    def _load_dicom_series(self, dicom_folder):
        """Load a DICOM series from a folder"""
        dicom_files = []
        for root, dirs, files in os.walk(dicom_folder):
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    pydicom.dcmread(filepath, stop_before_pixels=True)
                    dicom_files.append(filepath)
                except:
                    continue
        
        if not dicom_files:
            raise ValueError(f"No valid DICOM files found in {dicom_folder}")
        
        print(f"Found {len(dicom_files)} DICOM files")
        
        slices = []
        for filepath in dicom_files:
            try:
                ds = pydicom.dcmread(filepath)
                slices.append(ds)
            except:
                continue
        
        if not slices:
            raise ValueError("Could not read any DICOM files")
        
        print("Sorting DICOM slices...")
        
        if hasattr(slices[0], 'ImagePositionPatient'):
            print("Using ImagePositionPatient for sorting")
            slices.sort(key=lambda x: float(x.ImagePositionPatient[2]))
        elif hasattr(slices[0], 'InstanceNumber'):
            print("Using InstanceNumber for sorting")
            slices.sort(key=lambda x: int(x.InstanceNumber))
        elif hasattr(slices[0], 'SliceLocation'):
            print("Using SliceLocation for sorting")
            slices.sort(key=lambda x: float(x.SliceLocation))
        else:
            print("Warning: No standard DICOM position tags found. Sorting by filename.")
            slice_file_pairs = [(s, dicom_files[i]) for i, s in enumerate(slices)]
            slice_file_pairs.sort(key=lambda x: x[1])
            slices = [pair[0] for pair in slice_file_pairs]
        
        img_shape = slices[0].pixel_array.shape
        volume_shape = (img_shape[0], img_shape[1], len(slices))
        print(f"Creating volume with shape: {volume_shape}")
        
        volume = np.zeros(volume_shape)
        
        for i, s in enumerate(slices):
            pixel_data = s.pixel_array.astype(float)
            
            if hasattr(s, 'RescaleSlope') and hasattr(s, 'RescaleIntercept'):
                pixel_data = pixel_data * float(s.RescaleSlope) + float(s.RescaleIntercept)
            
            volume[:, :, i] = pixel_data
        
        pixel_spacing = [1.0, 1.0]
        if hasattr(slices[0], 'PixelSpacing'):
            pixel_spacing = [float(x) for x in slices[0].PixelSpacing]
        elif hasattr(slices[0], 'ImagerPixelSpacing'):
            pixel_spacing = [float(x) for x in slices[0].ImagerPixelSpacing]
        
        slice_thickness = 1.0
        
        if hasattr(slices[0], 'SliceThickness'):
            slice_thickness = float(slices[0].SliceThickness)
        elif len(slices) > 1:
            if hasattr(slices[0], 'ImagePositionPatient') and hasattr(slices[1], 'ImagePositionPatient'):
                slice_thickness = abs(float(slices[1].ImagePositionPatient[2]) -
                                      float(slices[0].ImagePositionPatient[2]))
            elif hasattr(slices[0], 'SliceLocation') and hasattr(slices[1], 'SliceLocation'):
                slice_thickness = abs(float(slices[1].SliceLocation) -
                                      float(slices[0].SliceLocation))
        
        affine = np.eye(4)
        affine[0, 0] = pixel_spacing[0]
        affine[1, 1] = pixel_spacing[1]
        affine[2, 2] = slice_thickness
        
        print(f"DICOM volume loaded: {volume.shape}")
        print(f"Pixel spacing: {pixel_spacing}, Slice thickness: {slice_thickness}")
        
        return volume, affine

    def select_path_interactive(self):
        """Interactive path selection on axial slice"""
        plt.ioff()
        
        fig, ax = plt.subplots(figsize=(10, 10))
        fig.canvas.manager.set_window_title('Curved MPR - Path Selection')
        
        im = ax.imshow(self.volume[:, :, self.current_slice].T,
                       cmap='gray', origin='lower')
        ax.set_title('Click to define curved path\n(Click points along the curve, press Enter when done)',
                     fontsize=12, pad=10, fontweight='bold')
        ax.set_xlabel('X', fontsize=11)
        ax.set_ylabel('Y', fontsize=11)
        plt.colorbar(im, ax=ax, label='Intensity')
        
        self.path_points = []
        self.selection_done = False
        points_plot, = ax.plot([], [], 'r-', linewidth=3, marker='o', markersize=10)
        
        def onclick(event):
            if event.inaxes == ax and event.button == 1 and not self.selection_done:
                x, y = event.xdata, event.ydata
                self.path_points.append([x, y, self.current_slice])
                
                xs = [p[0] for p in self.path_points]
                ys = [p[1] for p in self.path_points]
                points_plot.set_data(xs, ys)
                fig.canvas.draw_idle()
                print(f"Point {len(self.path_points)} added: ({x:.1f}, {y:.1f}, {self.current_slice})")
        
        def on_key(event):
            if event.key == 'enter' and not self.selection_done:
                self.selection_done = True
                print("\nPath selection completed!")
                plt.close(fig)
        
        cid_click = fig.canvas.mpl_connect('button_press_event', onclick)
        cid_key = fig.canvas.mpl_connect('key_press_event', on_key)
        
        plt.show(block=True)
        
        fig.canvas.mpl_disconnect(cid_click)
        fig.canvas.mpl_disconnect(cid_key)
        
        print(f"\nTotal points selected: {len(self.path_points)}")
        plt.ion()
        
        return np.array(self.path_points)
    
    def create_curved_path(self, num_points=200):
        """Create a smooth spline through the selected points"""
        if len(self.path_points) < 2:
            raise ValueError("Need at least 2 points to create a path")
        
        points = np.array(self.path_points)
        
        tck, u = splprep([points[:, 0], points[:, 1], points[:, 2]],
                         s=0, k=min(3, len(points) - 1))
        
        u_new = np.linspace(0, 1, num_points)
        smooth_path = splev(u_new, tck)
        
        self.smooth_path = np.array(smooth_path).T
        
        smooth_path_deriv = splev(u_new, tck, der=1)
        self.tangents = np.array(smooth_path_deriv).T
        
        for i in range(len(self.tangents)):
            norm = np.linalg.norm(self.tangents[i])
            if norm > 0:
                self.tangents[i] /= norm
        
        return self.smooth_path
    
    def extract_curved_mpr(self, width=150, height=100, depth_steps=15):
        """Extract the curved MPR reconstruction"""
        if self.smooth_path is None:
            raise ValueError("Must create curved path first")
        
        num_path_points = len(self.smooth_path)
        reconstruction = np.zeros((height, num_path_points))
        
        print(f"Extracting curved MPR: {height} (height) x {num_path_points} (along path)")
        print(f"Width sampling: {width} voxels, Depth steps: {depth_steps}")
        
        center = np.mean(self.smooth_path, axis=0)
        
        for i in range(num_path_points):
            point = self.smooth_path[i]
            tangent = self.tangents[i]
            
            normal_2d = np.array([-tangent[1], tangent[0], 0])
            norm_magnitude = np.linalg.norm(normal_2d)
            
            if norm_magnitude > 0:
                normal_2d = normal_2d / norm_magnitude
            else:
                to_center = center - point
                to_center[2] = 0
                to_center_norm = np.linalg.norm(to_center)
                if to_center_norm > 0:
                    normal_2d = to_center / to_center_norm
                else:
                    normal_2d = np.array([1, 0, 0])
            
            to_center = center - point
            to_center[2] = 0
            if np.dot(normal_2d, to_center) < 0:
                normal_2d = -normal_2d
            
            vertical = np.array([0, 0, 1])
            
            for v_idx, v_offset in enumerate(np.linspace(-height / 2, height / 2, height)):
                values = []
                
                for depth_offset in np.linspace(-width / 2, width / 2, depth_steps):
                    sample_point = (point +
                                    depth_offset * normal_2d +
                                    v_offset * vertical)
                    
                    if (0 <= sample_point[0] < self.volume.shape[0] - 1 and
                            0 <= sample_point[1] < self.volume.shape[1] - 1 and
                            0 <= sample_point[2] < self.volume.shape[2] - 1):
                        
                        try:
                            value = ndimage.map_coordinates(
                                self.volume,
                                [[sample_point[0]], [sample_point[1]], [sample_point[2]]],
                                order=1,
                                mode='constant',
                                cval=0
                            )[0]
                            values.append(value)
                        except:
                            pass
                
                if len(values) > 0:
                    reconstruction[v_idx, i] = np.max(values)
        
        self.curved_reconstruction = reconstruction
        print(f"Reconstruction complete. Value range: [{reconstruction.min():.2f}, {reconstruction.max():.2f}]")
        return reconstruction
    
    def visualize_results(self):
        """Visualize the curved reconstruction"""
        if self.curved_reconstruction is None:
            raise ValueError("Must extract curved MPR first")
        
        plt.ioff()
        
        # Window 1: Path visualization
        fig1 = plt.figure(figsize=(14, 6))
        fig1.canvas.manager.set_window_title('Path Visualization')
        
        ax1 = plt.subplot(121)
        ax1.imshow(self.volume[:, :, self.current_slice].T,
                   cmap='gray', origin='lower')
        
        if len(self.path_points) > 0:
            points = np.array(self.path_points)
            ax1.plot(points[:, 0], points[:, 1], 'ro-',
                     linewidth=3, markersize=10, label='Selected Points')
        
        if self.smooth_path is not None:
            ax1.plot(self.smooth_path[:, 0], self.smooth_path[:, 1],
                     'b-', linewidth=3, alpha=0.8, label='Smooth Path')
        
        ax1.set_title('Axial View with Curved Path', fontsize=12, fontweight='bold')
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.legend()
        
        ax2 = plt.subplot(122, projection='3d')
        if len(self.path_points) > 0:
            points = np.array(self.path_points)
            ax2.plot(points[:, 0], points[:, 1], points[:, 2],
                     'ro-', linewidth=3, markersize=10, label='Selected Points')
        
        if self.smooth_path is not None:
            ax2.plot(self.smooth_path[:, 0],
                     self.smooth_path[:, 1],
                     self.smooth_path[:, 2],
                     'b-', linewidth=3, label='Smooth Path')
        
        ax2.set_title('3D Path Visualization', fontsize=12, fontweight='bold')
        ax2.set_xlabel('X')
        ax2.set_ylabel('Y')
        ax2.set_zlabel('Z')
        ax2.legend()
        
        plt.tight_layout()
        
        # Window 2: Curved reconstruction
        height, width = self.curved_reconstruction.shape
        aspect_ratio = width / height
        
        fig_width = min(24, max(12, aspect_ratio * 6))
        fig_height = fig_width / aspect_ratio
        
        fig2 = plt.figure(figsize=(fig_width, fig_height))
        fig2.canvas.manager.set_window_title('Curved MPR Reconstruction')
        
        ax = plt.subplot(111)
        
        vmin = np.percentile(self.curved_reconstruction[self.curved_reconstruction > 0], 1)
        vmax = np.percentile(self.curved_reconstruction, 99.5)
        
        im = ax.imshow(self.curved_reconstruction,
                       cmap='gray',
                       aspect='auto',
                       origin='lower',
                       vmin=vmin,
                       vmax=vmax,
                       interpolation='bilinear')
        ax.set_title('Curved MPR Reconstruction (Panoramic View)',
                     fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel('Distance along curved path', fontsize=12)
        ax.set_ylabel('Vertical height', fontsize=12)
        
        cbar = plt.colorbar(im, ax=ax, label='Intensity', fraction=0.046, pad=0.04)
        cbar.set_label('Intensity', fontsize=11)
        
        plt.tight_layout()
        
        plt.show(block=True)
        plt.ion()
    
    def save_reconstruction(self, output_path):
        """Save the curved reconstruction"""
        if self.curved_reconstruction is None:
            raise ValueError("Must extract curved MPR first")
        
        height, width = self.curved_reconstruction.shape
        aspect_ratio = width / height
        fig_width = min(24, max(12, aspect_ratio * 6))
        fig_height = fig_width / aspect_ratio
        
        vmin = np.percentile(self.curved_reconstruction[self.curved_reconstruction > 0], 1)
        vmax = np.percentile(self.curved_reconstruction, 99.5)
        
        plt.figure(figsize=(fig_width, fig_height))
        plt.imshow(self.curved_reconstruction,
                   cmap='gray',
                   aspect='auto',
                   origin='lower',
                   vmin=vmin,
                   vmax=vmax,
                   interpolation='bilinear')
        plt.title('Curved MPR - Panoramic Reconstruction', fontsize=14, fontweight='bold')
        plt.xlabel('Distance along curved path', fontsize=12)
        plt.ylabel('Vertical height', fontsize=12)
        plt.colorbar(label='Intensity')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"Reconstruction saved to: {output_path}")


# ===== MAIN =====
def main():
    # Get initial file path from command line if provided
    initial_file = sys.argv[1] if len(sys.argv) > 1 else None
    
    root = tk.Tk()
    app = CurvedMPRViewerGUI(root, initial_file=initial_file)
    root.mainloop()


if __name__ == "__main__":
    main()