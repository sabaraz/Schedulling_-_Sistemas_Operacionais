import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import random
import os
from datetime import datetime
from models import Patient, Doctor
from schedulers import RoundRobin, SJF, SRTF, NPPriority

class HospitalSchedulerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hospital Scheduling Simulator")
        self.geometry("1200x800")
        self.configure(bg="#f0f0f0")
        
        self.patients = []
        self.doctors = []
        self.scheduler = None
        self.quantum = 20  # Default quantum value
        
        self.create_widgets()
        
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel for configuration
        left_panel = ttk.LabelFrame(main_frame, text="Configuration")
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=5, pady=5)
        
        # Algorithm selection
        ttk.Label(left_panel, text="Scheduling Algorithm:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.algorithm_var = tk.StringVar(value="Round Robin")
        algorithms = ["Round Robin", "Shortest Job First", "Shortest Remaining Time First", "Non-Preemptive Priority"]
        algorithm_dropdown = ttk.Combobox(left_panel, textvariable=self.algorithm_var, values=algorithms, state="readonly")
        algorithm_dropdown.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        algorithm_dropdown.bind("<<ComboboxSelected>>", self.on_algorithm_change)
        
        # Number of doctors
        ttk.Label(left_panel, text="Number of Doctors:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.doctors_var = tk.IntVar(value=1)
        doctors_dropdown = ttk.Combobox(left_panel, textvariable=self.doctors_var, values=[1, 2, 4], state="readonly")
        doctors_dropdown.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Quantum setting (for Round Robin)
        self.quantum_frame = ttk.Frame(left_panel)
        self.quantum_frame.grid(row=2, column=0, columnspan=2, sticky=tk.W, padx=5, pady=5)
        ttk.Label(self.quantum_frame, text="Quantum (ms):").pack(side=tk.LEFT)
        self.quantum_var = tk.IntVar(value=20)
        quantum_entry = ttk.Entry(self.quantum_frame, textvariable=self.quantum_var, width=10)
        quantum_entry.pack(side=tk.LEFT, padx=5)
        
        # Patient input section
        patient_frame = ttk.LabelFrame(left_panel, text="Add Patient")
        patient_frame.grid(row=3, column=0, columnspan=2, sticky=tk.W+tk.E, padx=5, pady=5)
        
        ttk.Label(patient_frame, text="ID:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.patient_id_var = tk.StringVar()
        ttk.Entry(patient_frame, textvariable=self.patient_id_var, width=10).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(patient_frame, text="Arrival Time (ms):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.arrival_time_var = tk.IntVar(value=0)
        ttk.Entry(patient_frame, textvariable=self.arrival_time_var, width=10).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(patient_frame, text="Burst Time (ms):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.burst_time_var = tk.IntVar(value=100)
        ttk.Entry(patient_frame, textvariable=self.burst_time_var, width=10).grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(patient_frame, text="Priority (1=highest):").grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
        self.priority_var = tk.IntVar(value=3)
        ttk.Entry(patient_frame, textvariable=self.priority_var, width=10).grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
        
        add_patient_btn = ttk.Button(patient_frame, text="Add Patient", command=self.add_patient)
        add_patient_btn.grid(row=4, column=0, columnspan=2, padx=5, pady=5)
        
        # Patient list
        patient_list_frame = ttk.LabelFrame(left_panel, text="Patient List")
        patient_list_frame.grid(row=4, column=0, columnspan=2, sticky=tk.W+tk.E+tk.N+tk.S, padx=5, pady=5)
        
        self.patient_listbox = tk.Listbox(patient_list_frame, height=10, width=40)
        self.patient_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        patient_scrollbar = ttk.Scrollbar(patient_list_frame, orient=tk.VERTICAL, command=self.patient_listbox.yview)
        patient_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.patient_listbox.config(yscrollcommand=patient_scrollbar.set)
        
        # Buttons for patient management
        patient_btn_frame = ttk.Frame(left_panel)
        patient_btn_frame.grid(row=5, column=0, columnspan=2, sticky=tk.W+tk.E, padx=5, pady=5)
        
        remove_patient_btn = ttk.Button(patient_btn_frame, text="Remove Selected", command=self.remove_patient)
        remove_patient_btn.pack(side=tk.LEFT, padx=5)
        
        clear_patients_btn = ttk.Button(patient_btn_frame, text="Clear All", command=self.clear_patients)
        clear_patients_btn.pack(side=tk.LEFT, padx=5)
        
        # Scenario buttons
        scenario_frame = ttk.LabelFrame(left_panel, text="Predefined Scenarios")
        scenario_frame.grid(row=6, column=0, columnspan=2, sticky=tk.W+tk.E, padx=5, pady=5)
        
        scenario1_btn = ttk.Button(scenario_frame, text="Scenario 1: Critical Emergency", 
                                  command=lambda: self.load_scenario(1))
        scenario1_btn.pack(fill=tk.X, padx=5, pady=2)
        
        scenario2_btn = ttk.Button(scenario_frame, text="Scenario 2: Overloaded Shift", 
                                  command=lambda: self.load_scenario(2))
        scenario2_btn.pack(fill=tk.X, padx=5, pady=2)
        
        scenario3_btn = ttk.Button(scenario_frame, text="Scenario 3: Modern Hospital", 
                                  command=lambda: self.load_scenario(3))
        scenario3_btn.pack(fill=tk.X, padx=5, pady=2)
        
        # Run simulation button
        run_btn = ttk.Button(left_panel, text="Run Simulation", command=self.run_simulation)
        run_btn.grid(row=7, column=0, columnspan=2, sticky=tk.W+tk.E, padx=5, pady=10)
        
        # Export results button
        export_btn = ttk.Button(left_panel, text="Export Results", command=self.export_results)
        export_btn.grid(row=8, column=0, columnspan=2, sticky=tk.W+tk.E, padx=5, pady=5)
        
        # Right panel for results
        self.right_panel = ttk.Notebook(main_frame)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Gantt chart tab
        self.gantt_frame = ttk.Frame(self.right_panel)
        self.right_panel.add(self.gantt_frame, text="Gantt Charts")
        
        # Metrics tab
        self.metrics_frame = ttk.Frame(self.right_panel)
        self.right_panel.add(self.metrics_frame, text="Metrics")
        
        # Execution log tab
        self.log_frame = ttk.Frame(self.right_panel)
        self.right_panel.add(self.log_frame, text="Execution Log")
        
        self.log_text = tk.Text(self.log_frame, wrap=tk.WORD, width=80, height=30)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        log_scrollbar = ttk.Scrollbar(self.log_text, orient=tk.VERTICAL, command=self.log_text.yview)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=log_scrollbar.set)
        
        # Update UI based on initial algorithm selection
        self.on_algorithm_change(None)
    
    def on_algorithm_change(self, event):
        # Show/hide quantum setting based on algorithm
        if self.algorithm_var.get() == "Round Robin":
            self.quantum_frame.grid()
        else:
            self.quantum_frame.grid_remove()
    
    def add_patient(self):
        patient_id = self.patient_id_var.get()
        if not patient_id:
            patient_id = f"P{len(self.patients) + 1}"
            
        arrival_time = self.arrival_time_var.get()
        burst_time = self.burst_time_var.get()
        priority = self.priority_var.get()
        
        if burst_time <= 0:
            messagebox.showerror("Invalid Input", "Burst time must be greater than 0")
            return
        
        # Check for duplicate ID
        for patient in self.patients:
            if patient.id == patient_id:
                messagebox.showerror("Duplicate ID", f"Patient with ID {patient_id} already exists")
                return
        
        new_patient = Patient(patient_id, arrival_time, burst_time, priority)
        self.patients.append(new_patient)
        
        # Update listbox
        self.update_patient_listbox()
        
        # Clear input fields
        self.patient_id_var.set(f"P{len(self.patients) + 1}")
        self.arrival_time_var.set(max(p.arrival_time for p in self.patients) + 20 if self.patients else 0)
        self.burst_time_var.set(100)
        self.priority_var.set(random.randint(1, 5))
    
    def update_patient_listbox(self):
        self.patient_listbox.delete(0, tk.END)
        for patient in sorted(self.patients, key=lambda p: p.arrival_time):
            self.patient_listbox.insert(tk.END, 
                                       f"{patient.id}: Arrival={patient.arrival_time}ms, Burst={patient.burst_time}ms, Priority={patient.priority}")
    
    def remove_patient(self):
        selected_idx = self.patient_listbox.curselection()
        if not selected_idx:
            return
            
        idx = selected_idx[0]
        self.patients.pop(idx)
        self.update_patient_listbox()
    
    def clear_patients(self):
        self.patients = []
        self.update_patient_listbox()
    
    def load_scenario(self, scenario_num):
        self.clear_patients()
        
        if scenario_num == 1:  # Critical Emergency (1 doctor, very different priorities)
            self.doctors_var.set(1)
            self.algorithm_var.set("Non-Preemptive Priority")
            self.patients = [
                Patient("P1", 0, 100, 3),
                Patient("P2", 10, 50, 1),  # Highest priority
                Patient("P3", 20, 80, 4),
                Patient("P4", 30, 30, 2),
                Patient("P5", 40, 60, 5)   # Lowest priority
            ]
            
        elif scenario_num == 2:  # Overloaded Shift (2 doctors, continuous arrivals and varied bursts)
            self.doctors_var.set(2)
            self.algorithm_var.set("Shortest Job First")
            self.patients = [
                Patient("P1", 0, 120, 3),
                Patient("P2", 0, 80, 2),
                Patient("P3", 20, 40, 3),
                Patient("P4", 30, 100, 2),
                Patient("P5", 40, 30, 1),
                Patient("P6", 50, 70, 3),
                Patient("P7", 60, 50, 2),
                Patient("P8", 70, 90, 1)
            ]
            
        elif scenario_num == 3:  # Modern Hospital (4 doctors, random arrivals and priorities)
            self.doctors_var.set(4)
            self.algorithm_var.set("Round Robin")
            self.quantum_var.set(30)
            
            # Generate 12 patients with random parameters
            for i in range(1, 13):
                arrival = (i-1) * 15 if i <= 6 else random.randint((i-6)*20, (i-5)*30)
                burst = random.randint(30, 150)
                priority = random.randint(1, 5)
                self.patients.append(Patient(f"P{i}", arrival, burst, priority))
        
        # Update UI
        self.update_patient_listbox()
        self.on_algorithm_change(None)
    
    def run_simulation(self):
        if not self.patients:
            messagebox.showerror("Error", "No patients to simulate")
            return
        
        # Clear previous results
        for widget in self.gantt_frame.winfo_children():
            widget.destroy()
            
        for widget in self.metrics_frame.winfo_children():
            widget.destroy()
            
        self.log_text.delete(1.0, tk.END)
        
        # Create doctors
        num_doctors = self.doctors_var.get()
        self.doctors = [Doctor(f"Doctor {i+1}") for i in range(num_doctors)]
        
        # Create scheduler based on selected algorithm
        algorithm = self.algorithm_var.get()
        if algorithm == "Round Robin":
            self.scheduler = RoundRobin(self.patients.copy(), self.doctors, self.quantum_var.get())
        elif algorithm == "Shortest Job First":
            self.scheduler = SJF(self.patients.copy(), self.doctors)
        elif algorithm == "Shortest Remaining Time First":
            self.scheduler = SRTF(self.patients.copy(), self.doctors)
        elif algorithm == "Non-Preemptive Priority":
            self.scheduler = NPPriority(self.patients.copy(), self.doctors)
        
        # Run simulation
        execution_log, gantt_data, metrics = self.scheduler.run()
        
        # Display execution log
        for log_entry in execution_log:
            self.log_text.insert(tk.END, log_entry + "\n")
        
        # Display Gantt charts
        self.display_gantt_charts(gantt_data)
        
        # Display metrics
        self.display_metrics(metrics)
    
    def display_gantt_charts(self, gantt_data):
        num_doctors = len(self.doctors)
        
        # Create figure with subplots for each doctor
        fig, axes = plt.subplots(num_doctors, 1, figsize=(10, 2*num_doctors), sharex=True)
        if num_doctors == 1:
            axes = [axes]  # Make axes iterable when there's only one doctor
        
        # Color map for patients
        # Use the recommended approach to avoid deprecation warning
        try:
            colors = plt.colormaps['tab20']
        except AttributeError:
            # Fallback for older matplotlib versions
            colors = plt.cm.get_cmap('tab20', len(self.patients))
        patient_colors = {p.id: colors(i) for i, p in enumerate(self.patients)}
        
        # Plot Gantt chart for each doctor
        max_time = 0
        for i, doctor in enumerate(self.doctors):
            ax = axes[i]
            doctor_data = gantt_data[doctor.id]
            
            y_pos = 0
            for segment in doctor_data:
                patient_id = segment['patient_id']
                start_time = segment['start_time']
                end_time = segment['end_time']
                duration = end_time - start_time
                
                if patient_id != 'idle':
                    ax.barh(y_pos, duration, left=start_time, height=0.5, 
                           color=patient_colors[patient_id], alpha=0.8, 
                           edgecolor='black', linewidth=1)
                    
                    # Add patient ID label
                    ax.text(start_time + duration/2, y_pos, patient_id, 
                           ha='center', va='center', color='black', fontweight='bold')
                else:
                    # Show idle time in light gray
                    ax.barh(y_pos, duration, left=start_time, height=0.5, 
                           color='lightgray', alpha=0.5, edgecolor='gray', 
                           linewidth=1, hatch='/')
                
                max_time = max(max_time, end_time)
            
            ax.set_yticks([0])
            ax.set_yticklabels([doctor.id])
            ax.grid(True, axis='x', linestyle='--', alpha=0.7)
            ax.set_axisbelow(True)
        
        # Set common x-axis properties
        axes[-1].set_xlabel('Time (ms)')
        axes[-1].set_xlim(0, max_time * 1.05)  # Add 5% margin
        
        # Add title
        fig.suptitle(f'Hospital Scheduling Simulation - {self.algorithm_var.get()}')
        fig.tight_layout()
        
        # Embed the figure in the tkinter window
        canvas = FigureCanvasTkAgg(fig, master=self.gantt_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def display_metrics(self, metrics):
        # Create a frame for metrics display
        metrics_display = ttk.Frame(self.metrics_frame)
        metrics_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Display overall metrics
        ttk.Label(metrics_display, text="Overall Metrics", font=("Arial", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))
        
        row = 1
        for metric, value in metrics['overall'].items():
            formatted_metric = metric.replace('_', ' ').title()
            ttk.Label(metrics_display, text=f"{formatted_metric}:").grid(
                row=row, column=0, sticky=tk.W, padx=(20, 10), pady=2)
            
            # Format value based on metric type
            if 'time' in metric.lower():
                formatted_value = f"{value:.2f} ms"
            elif 'utilization' in metric.lower():
                formatted_value = f"{value:.2f}%"
            else:
                formatted_value = str(value)
                
            ttk.Label(metrics_display, text=formatted_value).grid(
                row=row, column=1, sticky=tk.W, pady=2)
            row += 1
        
        # Display patient-specific metrics
        ttk.Label(metrics_display, text="\nPatient Metrics", font=("Arial", 12, "bold")).grid(
            row=row, column=0, columnspan=2, sticky=tk.W, pady=(20, 10))
        row += 1
        
        # Create a treeview for patient metrics
        columns = ("Patient ID", "Waiting Time", "Turnaround Time", "Response Time")
        patient_tree = ttk.Treeview(metrics_display, columns=columns, show="headings", height=10)
        
        # Configure columns
        for col in columns:
            patient_tree.heading(col, text=col)
            patient_tree.column(col, width=120, anchor=tk.CENTER)
        
        # Add patient data
        for patient_id, patient_metrics in metrics['patients'].items():
            values = (
                patient_id,
                f"{patient_metrics['waiting_time']:.2f} ms",
                f"{patient_metrics['turnaround_time']:.2f} ms",
                f"{patient_metrics['response_time']:.2f} ms"
            )
            patient_tree.insert("", tk.END, values=values)
        
        patient_tree.grid(row=row, column=0, columnspan=2, sticky=tk.W+tk.E, pady=10)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(metrics_display, orient=tk.VERTICAL, command=patient_tree.yview)
        scrollbar.grid(row=row, column=2, sticky=tk.NS, pady=10)
        patient_tree.configure(yscrollcommand=scrollbar.set)
    
    def export_results(self):
        if not hasattr(self, 'scheduler') or not self.scheduler:
            messagebox.showerror("Error", "No simulation results to export")
            return
        
        # Create export directory if it doesn't exist
        export_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")
        os.makedirs(export_dir, exist_ok=True)
        
        # Generate timestamp for filenames
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        algorithm_name = self.algorithm_var.get().replace(" ", "_")
        base_filename = f"{algorithm_name}_{timestamp}"
        
        # Export Gantt chart as image
        for widget in self.gantt_frame.winfo_children():
            if isinstance(widget, FigureCanvasTkAgg):
                fig = widget.figure
                img_path = os.path.join(export_dir, f"{base_filename}_gantt.png")
                fig.savefig(img_path, dpi=300, bbox_inches='tight')
                break
        
        # Export execution log as text file
        log_path = os.path.join(export_dir, f"{base_filename}_log.txt")
        with open(log_path, 'w') as f:
            f.write(self.log_text.get(1.0, tk.END))
        
        # Export metrics as text file
        metrics_path = os.path.join(export_dir, f"{base_filename}_metrics.txt")
        with open(metrics_path, 'w') as f:
            f.write(f"Hospital Scheduling Simulation - {self.algorithm_var.get()}\n")
            f.write(f"Number of Doctors: {self.doctors_var.get()}\n")
            f.write(f"Number of Patients: {len(self.patients)}\n\n")
            
            f.write("OVERALL METRICS:\n")
            for metric, value in self.scheduler.metrics['overall'].items():
                formatted_metric = metric.replace('_', ' ').title()
                if 'time' in metric.lower():
                    formatted_value = f"{value:.2f} ms"
                elif 'utilization' in metric.lower():
                    formatted_value = f"{value:.2f}%"
                else:
                    formatted_value = str(value)
                f.write(f"{formatted_metric}: {formatted_value}\n")
            
            f.write("\nPATIENT METRICS:\n")
            f.write("Patient ID\tWaiting Time\tTurnaround Time\tResponse Time\n")
            for patient_id, patient_metrics in self.scheduler.metrics['patients'].items():
                f.write(f"{patient_id}\t{patient_metrics['waiting_time']:.2f} ms\t")
                f.write(f"{patient_metrics['turnaround_time']:.2f} ms\t")
                f.write(f"{patient_metrics['response_time']:.2f} ms\n")
        
        messagebox.showinfo("Export Complete", 
                          f"Results exported to:\n{export_dir}\n\nFiles:\n- {base_filename}_gantt.png\n- {base_filename}_log.txt\n- {base_filename}_metrics.txt")

if __name__ == "__main__":
    app = HospitalSchedulerApp()
    app.mainloop()