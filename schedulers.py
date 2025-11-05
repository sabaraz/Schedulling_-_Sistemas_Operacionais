from abc import ABC, abstractmethod
import heapq

class Scheduler(ABC):
    """
    Abstract base class for all scheduling algorithms.
    """
    def __init__(self, patients, doctors):
        self.patients = patients
        self.doctors = doctors
        self.current_time = 0
        self.execution_log = []
        self.ready_queue = []
        self.completed_patients = []
        self.metrics = {
            'overall': {
                'average_waiting_time': 0,
                'average_turnaround_time': 0,
                'average_response_time': 0,
                'total_context_switches': 0,
                'cpu_utilization': 0
            },
            'patients': {}
        }
    
    def log(self, message):
        """
        Add a message to the execution log.
        """
        log_entry = f"[t={self.current_time}ms] {message}"
        self.execution_log.append(log_entry)
        return log_entry
    
    def reset_simulation(self):
        """
        Reset the simulation state.
        """
        self.current_time = 0
        self.execution_log = []
        self.ready_queue = []
        self.completed_patients = []
        
        # Reset all patients
        for patient in self.patients:
            patient.reset()
        
        # Reset all doctors
        for doctor in self.doctors:
            doctor.reset()
    
    def update_waiting_times(self):
        """
        Update waiting times for all arrived but incomplete patients.
        """
        for patient in self.patients:
            if not patient.is_completed():
                patient.update_waiting_time(self.current_time)
    
    def calculate_metrics(self):
        """
        Calculate performance metrics after simulation completes.
        """
        total_waiting_time = 0
        total_turnaround_time = 0
        total_response_time = 0
        total_context_switches = 0
        
        # Calculate metrics for each patient
        for patient in self.completed_patients:
            waiting_time = patient.waiting_time
            turnaround_time = patient.finish_time - patient.arrival_time
            response_time = patient.start_time - patient.arrival_time
            
            total_waiting_time += waiting_time
            total_turnaround_time += turnaround_time
            total_response_time += response_time
            
            # Store individual patient metrics
            self.metrics['patients'][patient.id] = {
                'waiting_time': waiting_time,
                'turnaround_time': turnaround_time,
                'response_time': response_time
            }
        
        # Count context switches
        for doctor in self.doctors:
            # Each segment in execution history represents a patient assignment or idle period
            # Context switches are the number of segments minus idle periods
            doctor_switches = sum(1 for segment in doctor.execution_history 
                                if segment['patient_id'] != 'idle') - 1
            if doctor_switches > 0:  # Avoid negative counts
                total_context_switches += doctor_switches
        
        # Calculate averages
        num_patients = len(self.completed_patients)
        if num_patients > 0:
            self.metrics['overall']['average_waiting_time'] = total_waiting_time / num_patients
            self.metrics['overall']['average_turnaround_time'] = total_turnaround_time / num_patients
            self.metrics['overall']['average_response_time'] = total_response_time / num_patients
        
        self.metrics['overall']['total_context_switches'] = total_context_switches
        
        # Calculate CPU utilization (doctor utilization)
        total_busy_time = sum(doctor.busy_time for doctor in self.doctors)
        total_simulation_time = self.current_time * len(self.doctors)  # Total available doctor time
        
        if total_simulation_time > 0:
            utilization = (total_busy_time / total_simulation_time) * 100
            self.metrics['overall']['cpu_utilization'] = utilization
    
    def get_available_doctors(self):
        """
        Return a list of doctors that are currently idle.
        """
        return [doctor for doctor in self.doctors if doctor.is_idle]
    
    def get_arrived_patients(self):
        """
        Return a list of patients that have arrived but not completed.
        """
        return [p for p in self.patients if p.is_arrived(self.current_time) and not p.is_completed() 
                and p not in self.ready_queue and p not in [d.current_patient for d in self.doctors if not d.is_idle]]
    
    def check_for_completed_patients(self):
        """
        Check if any patients have completed their treatment and release them.
        """
        for doctor in self.doctors:
            if not doctor.is_idle and doctor.current_patient.is_completed():
                patient = doctor.release_patient(self.current_time)
                patient.finish_time = self.current_time
                self.completed_patients.append(patient)
                self.log(f"{doctor.id} completes treatment of {patient.id}")
    
    @abstractmethod
    def update_ready_queue(self):
        """
        Update the ready queue based on the scheduling algorithm.
        This method must be implemented by subclasses.
        """
        pass
    
    @abstractmethod
    def schedule_patients(self):
        """
        Assign patients to available doctors based on the scheduling algorithm.
        This method must be implemented by subclasses.
        """
        pass
    
    def run(self):
        """
        Run the simulation until all patients are treated.
        Returns the execution log, Gantt chart data, and performance metrics.
        """
        self.reset_simulation()
        
        # Sort patients by arrival time
        self.patients.sort(key=lambda p: p.arrival_time)
        
        # Continue until all patients are completed
        while len(self.completed_patients) < len(self.patients):
            # Update waiting times for all patients
            self.update_waiting_times()
            
            # Check for completed patients
            self.check_for_completed_patients()
            
            # Update ready queue with newly arrived patients
            self.update_ready_queue()
            
            # Assign patients to available doctors
            self.schedule_patients()
            
            # If no events at current time, advance to next event time
            if all(doctor.is_idle for doctor in self.doctors) and not self.ready_queue:
                # Find next arrival time
                next_arrivals = [p.arrival_time for p in self.patients 
                               if p.arrival_time > self.current_time and not p.is_completed()]
                
                if next_arrivals:
                    # Record idle time for all doctors
                    next_time = min(next_arrivals)
                    for doctor in self.doctors:
                        doctor.record_idle_time(self.current_time, next_time)
                    
                    # Jump to next arrival
                    self.current_time = next_time
                    self.log(f"Time advances to {self.current_time}ms (next patient arrival)")
                else:
                    # No more arrivals, simulation should be done
                    break
            else:
                # Advance time by 1 unit
                self.current_time += 1
        
        # Calculate performance metrics
        self.calculate_metrics()
        
        # Prepare Gantt chart data
        gantt_data = {doctor.id: doctor.execution_history for doctor in self.doctors}
        
        return self.execution_log, gantt_data, self.metrics


class RoundRobin(Scheduler):
    """
    Round Robin scheduling algorithm (preemptive).
    Patients are treated in FIFO order, but each patient gets a fixed time quantum.
    """
    def __init__(self, patients, doctors, quantum):
        super().__init__(patients, doctors)
        self.quantum = quantum  # Time quantum for each patient
        self.time_in_quantum = {}  # Track time spent in current quantum for each patient
    
    def reset_simulation(self):
        super().reset_simulation()
        self.time_in_quantum = {patient.id: 0 for patient in self.patients}
    
    def update_ready_queue(self):
        # Add newly arrived patients to ready queue
        arrived_patients = self.get_arrived_patients()
        if arrived_patients:
            for patient in arrived_patients:
                self.ready_queue.append(patient)
                self.log(f"Patient {patient.id} arrived (burst={patient.burst_time}ms, priority={patient.priority})")
    
    def schedule_patients(self):
        available_doctors = self.get_available_doctors()
        
        # Check if any patient has reached its quantum
        for doctor in self.doctors:
            if not doctor.is_idle:
                patient = doctor.current_patient
                self.time_in_quantum[patient.id] += 1
                patient.remaining_time -= 1
                
                # If quantum is reached and patient is not completed, preempt
                if self.time_in_quantum[patient.id] >= self.quantum and not patient.is_completed():
                    released_patient = doctor.release_patient(self.current_time)
                    self.log(f"Quantum reached for {released_patient.id}, context switch -> {doctor.id} releases patient")
                    self.ready_queue.append(released_patient)
                    self.time_in_quantum[released_patient.id] = 0  # Reset quantum counter
                    available_doctors.append(doctor)
        
        # Assign patients to available doctors
        while available_doctors and self.ready_queue:
            doctor = available_doctors.pop(0)
            patient = self.ready_queue.pop(0)
            
            doctor.assign_patient(patient, self.current_time)
            self.log(f"{doctor.id} starts treating {patient.id} (remaining={patient.remaining_time}ms)")


class SJF(Scheduler):
    """
    Shortest Job First scheduling algorithm (non-preemptive).
    Patients with the shortest burst time are treated first.
    """
    def update_ready_queue(self):
        # Add newly arrived patients to ready queue
        arrived_patients = self.get_arrived_patients()
        if arrived_patients:
            for patient in arrived_patients:
                self.ready_queue.append(patient)
                self.log(f"Patient {patient.id} arrived (burst={patient.burst_time}ms, priority={patient.priority})")
            
            # Sort ready queue by burst time (shortest first)
            self.ready_queue.sort(key=lambda p: p.burst_time)
    
    def schedule_patients(self):
        available_doctors = self.get_available_doctors()
        
        # Update remaining time for patients being treated
        for doctor in self.doctors:
            if not doctor.is_idle:
                doctor.current_patient.remaining_time -= 1
        
        # Assign patients to available doctors
        while available_doctors and self.ready_queue:
            doctor = available_doctors.pop(0)
            patient = self.ready_queue.pop(0)  # Get patient with shortest burst time
            
            doctor.assign_patient(patient, self.current_time)
            self.log(f"{doctor.id} starts treating {patient.id} (burst={patient.burst_time}ms)")


class SRTF(Scheduler):
    """
    Shortest Remaining Time First scheduling algorithm (preemptive).
    Patients with the shortest remaining time are treated first.
    """
    def update_ready_queue(self):
        # Add newly arrived patients to ready queue
        arrived_patients = self.get_arrived_patients()
        if arrived_patients:
            for patient in arrived_patients:
                self.ready_queue.append(patient)
                self.log(f"Patient {patient.id} arrived (burst={patient.burst_time}ms, priority={patient.priority})")
            
            # Check if we need to preempt any doctor
            for doctor in self.doctors:
                if not doctor.is_idle:
                    current_patient = doctor.current_patient
                    # Find if there's a patient with shorter remaining time
                    for i, patient in enumerate(self.ready_queue):
                        if patient.remaining_time < current_patient.remaining_time:
                            # Preempt current patient
                            released_patient = doctor.release_patient(self.current_time)
                            self.log(f"{patient.id} has shorter remaining time, preempting {released_patient.id}")
                            self.ready_queue.append(released_patient)
                            
                            # Assign new patient
                            new_patient = self.ready_queue.pop(i)
                            doctor.assign_patient(new_patient, self.current_time)
                            self.log(f"{doctor.id} starts treating {new_patient.id} (remaining={new_patient.remaining_time}ms)")
                            break
            
            # Sort ready queue by remaining time (shortest first)
            self.ready_queue.sort(key=lambda p: p.remaining_time)
    
    def schedule_patients(self):
        available_doctors = self.get_available_doctors()
        
        # Update remaining time for patients being treated
        for doctor in self.doctors:
            if not doctor.is_idle:
                doctor.current_patient.remaining_time -= 1
        
        # Assign patients to available doctors
        while available_doctors and self.ready_queue:
            doctor = available_doctors.pop(0)
            patient = self.ready_queue.pop(0)  # Get patient with shortest remaining time
            
            doctor.assign_patient(patient, self.current_time)
            self.log(f"{doctor.id} starts treating {patient.id} (remaining={patient.remaining_time}ms)")


class NPPriority(Scheduler):
    """
    Non-Preemptive Priority scheduling algorithm.
    Patients with the highest priority (lowest priority number) are treated first.
    """
    def update_ready_queue(self):
        # Add newly arrived patients to ready queue
        arrived_patients = self.get_arrived_patients()
        if arrived_patients:
            for patient in arrived_patients:
                self.ready_queue.append(patient)
                self.log(f"Patient {patient.id} arrived (burst={patient.burst_time}ms, priority={patient.priority})")
            
            # Sort ready queue by priority (lowest number = highest priority)
            self.ready_queue.sort(key=lambda p: p.priority)
    
    def schedule_patients(self):
        available_doctors = self.get_available_doctors()
        
        # Update remaining time for patients being treated
        for doctor in self.doctors:
            if not doctor.is_idle:
                doctor.current_patient.remaining_time -= 1
        
        # Assign patients to available doctors
        while available_doctors and self.ready_queue:
            doctor = available_doctors.pop(0)
            patient = self.ready_queue.pop(0)  # Get patient with highest priority
            
            doctor.assign_patient(patient, self.current_time)
            self.log(f"{doctor.id} starts treating {patient.id} (priority={patient.priority})")