import sys
import numpy as np
import nibabel as nib
import pyvista as pv
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QFileDialog, QWidget, QLabel, QSlider, 
                             QSpinBox, QGroupBox, QCheckBox, QComboBox, QStatusBar,
                             QSplitter, QFrame, QRadioButton, QButtonGroup, QMessageBox)
from PyQt5.QtCore import Qt
from pyvistaqt import QtInteractor
from skimage import measure
import os
import pydicom


class NiftiViewer(QMainWindow):
    def __init__(self, nifti_path=None, mode='surface'):
        super().__init__()
        self.nifti_data = None
        self.current_mesh = None
        self.volume_actor = None
        self.initial_nifti_path = nifti_path
        self.initial_mode = mode
        
        # Slice actors for all three planes
        self.axial_actor = None
        self.coronal_actor = None
        self.sagittal_actor = None
        
        # Current slice indices for each plane
        self.axial_slice = 0
        self.coronal_slice = 0
        self.sagittal_slice = 0
        
        self.show_all_planes = True
        
        self.initUI()
        
        # Auto-load file if provided
        if self.initial_nifti_path and os.path.exists(self.initial_nifti_path):
            self.load_nifti_file(self.initial_nifti_path)
            
            # Set initial mode
            if mode == 'clipping':
                self.render_mode.setCurrentText('Multi-Planar (All 3 Planes)')
            else:  # surface
                self.render_mode.setCurrentText('Surface Rendering (Isosurface)')
        
    def initUI(self):
        self.setWindowTitle('NIFTI 3D Viewer - Surface Rendering & Clipping Planes')
        self.setGeometry(100, 100, 1400, 900)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Horizontal)
        central_widget.setLayout(QHBoxLayout())
        central_widget.layout().addWidget(splitter)
        
        # Create control panel
        control_panel = self.create_control_panel()
        splitter.addWidget(control_panel)
        
        # Create 3D viewer
        self.plotter = QtInteractor(self)
        splitter.addWidget(self.plotter.interactor)
        
        # Set splitter proportions
        splitter.setSizes([380, 1020])
        
        # Setup PyVista plotter
        self.plotter.set_background('black')
        self.plotter.add_axes()
        
        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage('Ready - Load a NIFTI or DICOM file to begin')
        
    def create_control_panel(self):
        # Create control panel widget
        control_widget = QWidget()
        control_widget.setMaximumWidth(380)
        control_widget.setMinimumWidth(320)
        layout = QVBoxLayout(control_widget)
        
        # ===== HEADER WITH EXIT BUTTON =====
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #1E3A5F; padding: 10px;")
        header_layout = QHBoxLayout(header_frame)
        
        title_label = QLabel('📊 CONTROLS')
        title_label.setStyleSheet("color: #00D9FF; font-size: 14px; font-weight: bold;")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Exit button
        exit_btn = QPushButton('✕ EXIT')
        exit_btn.setStyleSheet("""
            QPushButton {
                background-color: #5A3A3A;
                color: #FF6B6B;
                font-weight: bold;
                padding: 8px 15px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #7A4A4A;
            }
        """)
        exit_btn.clicked.connect(self.exit_application)
        header_layout.addWidget(exit_btn)
        
        layout.addWidget(header_frame)
        
        # File loading section
        file_group = QGroupBox("File Operations")
        file_layout = QVBoxLayout(file_group)
        
        self.load_btn = QPushButton('📂 Load NIFTI/DICOM File')
        self.load_btn.clicked.connect(lambda: self.load_nifti_file())
        file_layout.addWidget(self.load_btn)
        
        self.file_label = QLabel('No file loaded')
        self.file_label.setWordWrap(True)
        file_layout.addWidget(self.file_label)
        
        layout.addWidget(file_group)
        
        # Visualization options
        viz_group = QGroupBox("Visualization Mode")
        viz_layout = QVBoxLayout(viz_group)
        
        # Render mode selection
        viz_layout.addWidget(QLabel('Render Mode:'))
        self.render_mode = QComboBox()
        self.render_mode.addItems([
            'Multi-Planar (All 3 Planes)', 
            'Surface Rendering (Isosurface)',
            'Volume Rendering',
            'Combined (Planes + Surface)'
        ])
        self.render_mode.currentTextChanged.connect(self.update_visualization)
        viz_layout.addWidget(self.render_mode)
        
        # Show/Hide individual planes (only for multi-planar modes)
        self.planes_widget = QWidget()
        planes_layout = QVBoxLayout(self.planes_widget)
        planes_layout.setContentsMargins(0, 0, 0, 0)
        
        self.show_axial = QCheckBox('Show Axial Plane')
        self.show_axial.setChecked(True)
        self.show_axial.stateChanged.connect(self.toggle_planes)
        planes_layout.addWidget(self.show_axial)
        
        self.show_coronal = QCheckBox('Show Coronal Plane')
        self.show_coronal.setChecked(True)
        self.show_coronal.stateChanged.connect(self.toggle_planes)
        planes_layout.addWidget(self.show_coronal)
        
        self.show_sagittal = QCheckBox('Show Sagittal Plane')
        self.show_sagittal.setChecked(True)
        self.show_sagittal.stateChanged.connect(self.toggle_planes)
        planes_layout.addWidget(self.show_sagittal)
        
        viz_layout.addWidget(self.planes_widget)
        
        layout.addWidget(viz_group)
        
        # === SLICE NAVIGATION CONTROLS ===
        self.slice_controls_widget = QWidget()
        slice_controls_layout = QVBoxLayout(self.slice_controls_widget)
        slice_controls_layout.setContentsMargins(0, 0, 0, 0)
        
        # AXIAL PLANE CONTROLS
        axial_group = QGroupBox("🔵 Axial Plane (Top View)")
        axial_layout = QVBoxLayout(axial_group)
        
        axial_layout.addWidget(QLabel('Slice Position:'))
        self.axial_slider = QSlider(Qt.Horizontal)
        self.axial_slider.setRange(0, 100)
        self.axial_slider.setValue(50)
        self.axial_slider.valueChanged.connect(self.update_axial_slice)
        axial_layout.addWidget(self.axial_slider)
        
        self.axial_label = QLabel('Slice: 50 / 100')
        axial_layout.addWidget(self.axial_label)
        
        axial_nav = QHBoxLayout()
        axial_prev = QPushButton('◄')
        axial_next = QPushButton('►')
        axial_prev.clicked.connect(lambda: self.navigate_slice('axial', -1))
        axial_next.clicked.connect(lambda: self.navigate_slice('axial', 1))
        axial_nav.addWidget(axial_prev)
        axial_nav.addWidget(axial_next)
        axial_layout.addLayout(axial_nav)
        
        slice_controls_layout.addWidget(axial_group)
        
        # CORONAL PLANE CONTROLS
        coronal_group = QGroupBox("🟢 Coronal Plane (Front View)")
        coronal_layout = QVBoxLayout(coronal_group)
        
        coronal_layout.addWidget(QLabel('Slice Position:'))
        self.coronal_slider = QSlider(Qt.Horizontal)
        self.coronal_slider.setRange(0, 100)
        self.coronal_slider.setValue(50)
        self.coronal_slider.valueChanged.connect(self.update_coronal_slice)
        coronal_layout.addWidget(self.coronal_slider)
        
        self.coronal_label = QLabel('Slice: 50 / 100')
        coronal_layout.addWidget(self.coronal_label)
        
        coronal_nav = QHBoxLayout()
        coronal_prev = QPushButton('◄')
        coronal_next = QPushButton('►')
        coronal_prev.clicked.connect(lambda: self.navigate_slice('coronal', -1))
        coronal_next.clicked.connect(lambda: self.navigate_slice('coronal', 1))
        coronal_nav.addWidget(coronal_prev)
        coronal_nav.addWidget(coronal_next)
        coronal_layout.addLayout(coronal_nav)
        
        slice_controls_layout.addWidget(coronal_group)
        
        # SAGITTAL PLANE CONTROLS
        sagittal_group = QGroupBox("🟡 Sagittal Plane (Side View)")
        sagittal_layout = QVBoxLayout(sagittal_group)
        
        sagittal_layout.addWidget(QLabel('Slice Position:'))
        self.sagittal_slider = QSlider(Qt.Horizontal)
        self.sagittal_slider.setRange(0, 100)
        self.sagittal_slider.setValue(50)
        self.sagittal_slider.valueChanged.connect(self.update_sagittal_slice)
        sagittal_layout.addWidget(self.sagittal_slider)
        
        self.sagittal_label = QLabel('Slice: 50 / 100')
        sagittal_layout.addWidget(self.sagittal_label)
        
        sagittal_nav = QHBoxLayout()
        sagittal_prev = QPushButton('◄')
        sagittal_next = QPushButton('►')
        sagittal_prev.clicked.connect(lambda: self.navigate_slice('sagittal', -1))
        sagittal_next.clicked.connect(lambda: self.navigate_slice('sagittal', 1))
        sagittal_nav.addWidget(sagittal_prev)
        sagittal_nav.addWidget(sagittal_next)
        sagittal_layout.addLayout(sagittal_nav)
        
        slice_controls_layout.addWidget(sagittal_group)
        
        layout.addWidget(self.slice_controls_widget)
        
        # === SURFACE RENDERING OPTIONS ===
        self.surface_group = QGroupBox("Surface Rendering Options")
        surface_layout = QVBoxLayout(self.surface_group)
        
        # Threshold for surface rendering
        surface_layout.addWidget(QLabel('Threshold (Isosurface Level):'))
        self.threshold_slider = QSlider(Qt.Horizontal)
        self.threshold_slider.setRange(0, 1000)
        self.threshold_slider.setValue(500)
        self.threshold_slider.valueChanged.connect(self.update_threshold)
        surface_layout.addWidget(self.threshold_slider)
        
        self.threshold_label = QLabel('Threshold: 500')
        surface_layout.addWidget(self.threshold_label)
        
        # Smoothing option
        self.smooth_checkbox = QCheckBox('Smooth Surface')
        self.smooth_checkbox.setChecked(True)
        self.smooth_checkbox.stateChanged.connect(self.update_visualization)
        surface_layout.addWidget(self.smooth_checkbox)
        
        # Smoothing iterations
        smooth_iter_layout = QHBoxLayout()
        smooth_iter_layout.addWidget(QLabel('Smoothing Iterations:'))
        self.smooth_iterations = QSpinBox()
        self.smooth_iterations.setRange(0, 200)
        self.smooth_iterations.setValue(50)
        self.smooth_iterations.valueChanged.connect(self.update_visualization)
        smooth_iter_layout.addWidget(self.smooth_iterations)
        surface_layout.addLayout(smooth_iter_layout)
        
        # Surface color
        surface_layout.addWidget(QLabel('Surface Color:'))
        self.surface_color_combo = QComboBox()
        self.surface_color_combo.addItems([
            'Light Blue', 'Skin Tone', 'Bone White', 
            'Red', 'Green', 'Gray', 'Gold'
        ])
        self.surface_color_combo.currentTextChanged.connect(self.update_visualization)
        surface_layout.addWidget(self.surface_color_combo)
        
        layout.addWidget(self.surface_group)
        
        # Display settings
        display_group = QGroupBox("Display Settings")
        display_layout = QVBoxLayout(display_group)
        
        # Opacity control
        display_layout.addWidget(QLabel('Opacity:'))
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setValue(100)
        self.opacity_slider.valueChanged.connect(self.update_opacity)
        display_layout.addWidget(self.opacity_slider)
        
        self.opacity_label = QLabel('Opacity: 100%')
        display_layout.addWidget(self.opacity_label)
        
        # Colormap (for planes and volume)
        display_layout.addWidget(QLabel('Colormap:'))
        self.colormap_combo = QComboBox()
        self.colormap_combo.addItems(['gray', 'viridis', 'plasma', 'inferno', 'magma', 'hot', 'cool', 'bone'])
        self.colormap_combo.currentTextChanged.connect(self.update_colormap)
        display_layout.addWidget(self.colormap_combo)
        
        layout.addWidget(display_group)
        
        # Data information
        info_group = QGroupBox("Data Information")
        info_layout = QVBoxLayout(info_group)
        
        self.info_label = QLabel('No data loaded')
        self.info_label.setWordWrap(True)
        info_layout.addWidget(self.info_label)
        
        layout.addWidget(info_group)
        
        # Control buttons
        buttons_layout = QHBoxLayout()
        reset_btn = QPushButton('🔄 Reset View')
        reset_btn.clicked.connect(self.reset_view)
        buttons_layout.addWidget(reset_btn)
        
        center_btn = QPushButton('🎯 Center')
        center_btn.clicked.connect(self.center_slices)
        buttons_layout.addWidget(center_btn)
        layout.addLayout(buttons_layout)
        
        # Add stretch
        layout.addStretch()
        
        # Initially hide/show appropriate controls
        self.update_control_visibility()
        
        return control_widget
    
    def exit_application(self):
        """Exit the application with confirmation"""
        reply = QMessageBox.question(
            self,
            'Exit',
            'Are you sure you want to exit?',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.close()
            QApplication.quit()
                
    def update_control_visibility(self):
        """Show/hide controls based on render mode"""
        mode = self.render_mode.currentText()
        
        # Show slice controls for multi-planar modes
        show_slices = 'Planar' in mode or 'Combined' in mode
        self.slice_controls_widget.setVisible(show_slices)
        self.planes_widget.setVisible(show_slices)
        
        # Show surface controls for surface modes
        show_surface = 'Surface' in mode or 'Combined' in mode
        self.surface_group.setVisible(show_surface)
    
    def load_nifti_file(self, file_path=None):
        if file_path is None:
            file_path, _ = QFileDialog.getOpenFileName(
                self, 
                'Load NIFTI or DICOM File', 
                '', 
                'Medical Image files (*.nii *.nii.gz *.dcm);;All files (*)'
            )
        
        if file_path:
            try:
                # Check if it's a DICOM file
                if file_path.lower().endswith('.dcm'):
                    # Load single DICOM file
                    self.statusBar.showMessage('Loading DICOM file...')
                    ds = pydicom.dcmread(file_path)
                    self.nifti_data = ds.pixel_array.astype(float)
                    
                    # Apply rescale if present
                    if hasattr(ds, 'RescaleSlope') and hasattr(ds, 'RescaleIntercept'):
                        self.nifti_data = self.nifti_data * float(ds.RescaleSlope) + float(ds.RescaleIntercept)
                    
                    # Make it 3D if it's 2D
                    if self.nifti_data.ndim == 2:
                        self.nifti_data = self.nifti_data[:, :, np.newaxis]
                else:
                    # Load NIFTI file
                    self.statusBar.showMessage('Loading NIFTI file...')
                    nifti_img = nib.load(file_path)
                    self.nifti_data = nifti_img.get_fdata()
                
                # Update file label
                filename = os.path.basename(file_path)
                self.file_label.setText(f'Loaded: {filename}')
                
                # Update data info
                shape = self.nifti_data.shape
                data_min, data_max = self.nifti_data.min(), self.nifti_data.max()
                info_text = f"Shape: {shape}\nMin: {data_min:.2f}\nMax: {data_max:.2f}\nData type: {self.nifti_data.dtype}"
                self.info_label.setText(info_text)
                
                # Update threshold slider range based on data
                self.threshold_slider.setRange(int(data_min), int(data_max))
                self.threshold_slider.setValue(int((data_min + data_max) / 2))
                
                # Update all slice sliders
                self.update_all_slice_ranges()
                
                # Update visualization
                self.update_visualization()
                
                self.statusBar.showMessage(f'✅ Loaded: {filename}')
                
            except Exception as e:
                self.statusBar.showMessage(f'❌ Error loading file: {str(e)}')
                print(f"Error details: {e}")
    
    def update_all_slice_ranges(self):
        """Update all slice slider ranges based on data shape"""
        if self.nifti_data is None:
            return
        
        shape = self.nifti_data.shape
        
        # Axial (Z axis)
        if len(shape) > 2:
            self.axial_slider.setRange(0, shape[2] - 1)
            self.axial_slice = shape[2] // 2
            self.axial_slider.setValue(self.axial_slice)
        
        # Coronal (Y axis)
        self.coronal_slider.setRange(0, shape[1] - 1)
        self.coronal_slice = shape[1] // 2
        self.coronal_slider.setValue(self.coronal_slice)
        
        # Sagittal (X axis)
        self.sagittal_slider.setRange(0, shape[0] - 1)
        self.sagittal_slice = shape[0] // 2
        self.sagittal_slider.setValue(self.sagittal_slice)
        
        self.update_all_labels()
    
    def update_all_labels(self):
        """Update all slice position labels"""
        if self.nifti_data is None:
            return
        
        shape = self.nifti_data.shape
        if len(shape) > 2:
            self.axial_label.setText(f'Slice: {self.axial_slice + 1} / {shape[2]}')
        self.coronal_label.setText(f'Slice: {self.coronal_slice + 1} / {shape[1]}')
        self.sagittal_label.setText(f'Slice: {self.sagittal_slice + 1} / {shape[0]}')
    
    def update_axial_slice(self):
        self.axial_slice = self.axial_slider.value()
        self.update_all_labels()
        mode = self.render_mode.currentText()
        if 'Planar' in mode or 'Combined' in mode:
            self.render_all_planes()
    
    def update_coronal_slice(self):
        self.coronal_slice = self.coronal_slider.value()
        self.update_all_labels()
        mode = self.render_mode.currentText()
        if 'Planar' in mode or 'Combined' in mode:
            self.render_all_planes()
    
    def update_sagittal_slice(self):
        self.sagittal_slice = self.sagittal_slider.value()
        self.update_all_labels()
        mode = self.render_mode.currentText()
        if 'Planar' in mode or 'Combined' in mode:
            self.render_all_planes()
    
    def navigate_slice(self, plane, delta):
        """Navigate to next/previous slice for specific plane"""
        if plane == 'axial':
            new_val = self.axial_slice + delta
            new_val = max(0, min(new_val, self.axial_slider.maximum()))
            self.axial_slider.setValue(new_val)
        elif plane == 'coronal':
            new_val = self.coronal_slice + delta
            new_val = max(0, min(new_val, self.coronal_slider.maximum()))
            self.coronal_slider.setValue(new_val)
        else:  # sagittal
            new_val = self.sagittal_slice + delta
            new_val = max(0, min(new_val, self.sagittal_slider.maximum()))
            self.sagittal_slider.setValue(new_val)
    
    def center_slices(self):
        """Center all slices to middle position"""
        if self.nifti_data is None:
            return
        
        shape = self.nifti_data.shape
        if len(shape) > 2:
            self.axial_slider.setValue(shape[2] // 2)
        self.coronal_slider.setValue(shape[1] // 2)
        self.sagittal_slider.setValue(shape[0] // 2)
    
    def toggle_planes(self):
        """Show/hide individual planes"""
        mode = self.render_mode.currentText()
        if 'Planar' in mode or 'Combined' in mode:
            self.render_all_planes()
    
    def update_visualization(self):
        if self.nifti_data is None:
            return
        
        # Update control visibility
        self.update_control_visibility()
        
        # Clear previous visualization
        self.plotter.clear()
        self.plotter.add_axes()
        
        render_mode = self.render_mode.currentText()
        
        if render_mode == 'Multi-Planar (All 3 Planes)':
            self.render_all_planes()
        elif render_mode == 'Surface Rendering (Isosurface)':
            self.render_surface()
        elif render_mode == 'Volume Rendering':
            self.render_volume()
        elif render_mode == 'Combined (Planes + Surface)':
            self.render_combined()
            
        self.plotter.reset_camera()
           
    def render_all_planes(self):
        """Render all three orthogonal planes simultaneously"""
        try:
            # Clear only the plane actors, keep surface if in combined mode
            if self.render_mode.currentText() != 'Combined (Planes + Surface)':
                self.plotter.clear()
                self.plotter.add_axes()
            else:
                # Remove only plane actors
                if self.axial_actor is not None:
                    self.plotter.remove_actor(self.axial_actor)
                if self.coronal_actor is not None:
                    self.plotter.remove_actor(self.coronal_actor)
                if self.sagittal_actor is not None:
                    self.plotter.remove_actor(self.sagittal_actor)
            
            opacity = self.opacity_slider.value() / 100.0
            cmap = self.colormap_combo.currentText()
            
            shape = self.nifti_data.shape
            
            # AXIAL PLANE
            if self.show_axial.isChecked() and len(shape) > 2:
                axial_data = self.nifti_data[:, :, self.axial_slice]
                axial_grid = pv.ImageData(dimensions=(axial_data.shape[0], axial_data.shape[1], 1))
                axial_grid.point_data['values'] = axial_data.T.flatten()
                axial_grid.origin = (0, 0, self.axial_slice)
                
                self.axial_actor = self.plotter.add_mesh(
                    axial_grid,
                    cmap=cmap,
                    opacity=opacity,
                    name='axial',
                    show_scalar_bar=False
                )
            
            # CORONAL PLANE
            if self.show_coronal.isChecked():
                if len(shape) > 2:
                    coronal_data = self.nifti_data[:, self.coronal_slice, :]
                else:
                    coronal_data = self.nifti_data[:, self.coronal_slice]
                    coronal_data = coronal_data[:, np.newaxis]
                
                coronal_grid = pv.ImageData(dimensions=(coronal_data.shape[0], 1, coronal_data.shape[1] if len(coronal_data.shape) > 1 else 1))
                coronal_grid.point_data['values'] = coronal_data.T.flatten()
                coronal_grid.origin = (0, self.coronal_slice, 0)
                
                self.coronal_actor = self.plotter.add_mesh(
                    coronal_grid,
                    cmap=cmap,
                    opacity=opacity,
                    name='coronal',
                    show_scalar_bar=False
                )
            
            # SAGITTAL PLANE
            if self.show_sagittal.isChecked():
                if len(shape) > 2:
                    sagittal_data = self.nifti_data[self.sagittal_slice, :, :]
                else:
                    sagittal_data = self.nifti_data[self.sagittal_slice, :]
                    sagittal_data = sagittal_data[:, np.newaxis]
                
                sagittal_grid = pv.ImageData(dimensions=(1, sagittal_data.shape[0], sagittal_data.shape[1] if len(sagittal_data.shape) > 1 else 1))
                sagittal_grid.point_data['values'] = sagittal_data.T.flatten()
                sagittal_grid.origin = (self.sagittal_slice, 0, 0)
                
                self.sagittal_actor = self.plotter.add_mesh(
                    sagittal_grid,
                    cmap=cmap,
                    opacity=opacity,
                    name='sagittal',
                    show_scalar_bar=False
                )
            
            # Add bounding box
            bounds = [0, shape[0], 0, shape[1], 0, shape[2] if len(shape) > 2 else 1]
            self.plotter.add_bounding_box(bounds=bounds, color='cyan', line_width=2, corner_factor=0.3)
            
            # Add scalar bar
            self.plotter.add_scalar_bar(title='Intensity', vertical=True, position_x=0.85)
            
        except Exception as e:
            self.statusBar.showMessage(f'❌ Error rendering planes: {str(e)}')
            print(f"Debug - Error: {e}")
    
    def render_surface(self):
        """Render isosurface using marching cubes algorithm"""
        try:
            self.statusBar.showMessage('🔄 Generating surface...')
            
            threshold = self.threshold_slider.value()
            
            # Generate isosurface using marching cubes
            verts, faces, normals, values = measure.marching_cubes(
                self.nifti_data, 
                level=threshold
            )
            
            # Create PyVista mesh
            faces_pv = np.c_[np.full(len(faces), 3), faces]
            mesh = pv.PolyData(verts, faces_pv)
            
            # Smooth if requested
            if self.smooth_checkbox.isChecked():
                iterations = self.smooth_iterations.value()
                mesh = mesh.smooth(n_iter=iterations, relaxation_factor=0.1)
            
            # Get color based on selection
            color = self.get_surface_color()
            
            # Add mesh to plotter
            opacity = self.opacity_slider.value() / 100.0
            self.current_mesh = self.plotter.add_mesh(
                mesh,
                color=color,
                opacity=opacity,
                smooth_shading=True,
                name='surface'
            )
            
            self.statusBar.showMessage(f'✅ Surface rendered with {len(verts)} vertices')
            
        except Exception as e:
            self.statusBar.showMessage(f'❌ Error in surface rendering: {str(e)}')
            print(f"Surface rendering error: {e}")
    
    def render_combined(self):
        """Render both planes and surface together"""
        try:
            # First render surface
            self.render_surface()
            
            # Then add planes with lower opacity
            original_opacity = self.opacity_slider.value()
            self.opacity_slider.setValue(min(70, original_opacity))
            
            self.render_all_planes()
            
            self.opacity_slider.setValue(original_opacity)
            
        except Exception as e:
            self.statusBar.showMessage(f'❌ Error in combined rendering: {str(e)}')
    
    def render_volume(self):
        """Render volume using PyVista's volume rendering"""
        try:
            grid = pv.ImageData(dimensions=self.nifti_data.shape)
            grid.point_data['values'] = self.nifti_data.flatten(order='F')
            
            opacity = self.opacity_slider.value() / 100.0
            self.volume_actor = self.plotter.add_volume(
                grid, 
                cmap=self.colormap_combo.currentText(),
                opacity='sigmoid',
                scalar_bar_args={'title': 'Intensity'}
            )
            
            self.statusBar.showMessage('✅ Volume rendered')
            
        except Exception as e:
            self.statusBar.showMessage(f'❌ Error in volume rendering: {str(e)}')
    
    def get_surface_color(self):
        """Get color based on dropdown selection"""
        color_map = {
            'Light Blue': 'lightblue',
            'Skin Tone': '#FFD4A3',
            'Bone White': '#F5F5DC',
            'Red': 'red',
            'Green': 'green',
            'Gray': 'gray',
            'Gold': 'gold'
        }
        return color_map.get(self.surface_color_combo.currentText(), 'lightblue')
    
    def update_threshold(self):
        threshold = self.threshold_slider.value()
        self.threshold_label.setText(f'Threshold: {threshold}')
        
        mode = self.render_mode.currentText()
        if 'Surface' in mode:
            self.update_visualization()
    
    def update_opacity(self):
        opacity = self.opacity_slider.value()
        self.opacity_label.setText(f'Opacity: {opacity}%')
        
        mode = self.render_mode.currentText()
        if 'Planar' in mode or 'Combined' in mode:
            self.render_all_planes()
        elif 'Surface' in mode:
            self.update_visualization()
    
    def update_colormap(self):
        """Update colormap for current visualization"""
        if self.nifti_data is not None:
            mode = self.render_mode.currentText()
            if 'Planar' in mode or 'Combined' in mode:
                self.render_all_planes()
            elif 'Volume' in mode:
                self.update_visualization()
    
    def reset_view(self):
        """Reset camera view"""
        self.plotter.reset_camera()
        self.plotter.view_isometric()


def main(nifti_path=None, mode='surface'):
    app = QApplication(sys.argv)
    
    # Check for required packages
    try:
        import nibabel
        import pyvista
        import pyvistaqt
        from skimage import measure
        import pydicom
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please install: pip install nibabel pyvista pyvistaqt PyQt5 scikit-image numpy matplotlib pydicom")
        return
    
    viewer = NiftiViewer(nifti_path=nifti_path, mode=mode)
    viewer.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    # Parse command line arguments
    nifti_path = sys.argv[1] if len(sys.argv) > 1 else None
    mode = sys.argv[2] if len(sys.argv) > 2 else 'surface'
    main(nifti_path=nifti_path, mode=mode)