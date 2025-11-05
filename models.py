class Patient:
    """
    Represents a patient in the hospital scheduling simulation.
    Equivalent to a process in CPU scheduling.
    """
    def __init__(self, id, arrival_time, burst_time, priority):
        self.id = id                          # Patient identifier
        self.arrival_time = arrival_time      # Time when patient arrives at hospital
        self.burst_time = burst_time          # Total treatment time needed
        self.priority = priority              # Priority level (1 = highest)
        
        # For tracking execution
        self.remaining_time = burst_time      # Remaining treatment time
        self.start_time = None                # First time patient is attended
        self.finish_time = None               # Time when treatment is completed
        self.waiting_time = 0                 # Total time spent waiting
        self.last_execution_end = arrival_time  # Last time this patient was being treated
    
    def reset(self):
        """
        Reset patient state for a new simulation run.
        """
        self.remaining_time = self.burst_time
        self.start_time = None
        self.finish_time = None
        self.waiting_time = 0
        self.last_execution_end = self.arrival_time
    
    def is_arrived(self, current_time):
        """
        Check if the patient has arrived at the given time.
        """
        return current_time >= self.arrival_time
    
    def is_completed(self):
        """
        Check if the patient's treatment is completed.
        """
        return self.remaining_time <= 0
    
    def update_waiting_time(self, current_time):
        """
        Update the waiting time for this patient.
        """
        if self.is_arrived(current_time) and not self.is_completed():
            # Only count waiting time after arrival and before completion
            wait_since_last = current_time - self.last_execution_end
            if wait_since_last > 0:
                self.waiting_time += wait_since_last
    
    def __str__(self):
        return f"{self.id} (Arrival: {self.arrival_time}, Burst: {self.burst_time}, Priority: {self.priority})"


class Doctor:
    """
    Represents a doctor in the hospital scheduling simulation.
    Equivalent to a CPU core in process scheduling.
    """
    def __init__(self, id):
        self.id = id                  # Doctor identifier
        self.current_patient = None   # Patient currently being treated
        self.is_idle = True           # Whether the doctor is currently idle
        self.busy_time = 0            # Total time doctor has been treating patients
        self.execution_history = []   # List of treatment segments for Gantt chart
    
    def assign_patient(self, patient, current_time):
        """
        Assign a patient to this doctor.
        """
        self.current_patient = patient
        self.is_idle = False
        
        # If this is the first time the patient is being treated, record start time
        if patient.start_time is None:
            patient.start_time = current_time
        
        # Update patient's last execution time
        patient.last_execution_end = current_time
    
    def release_patient(self, current_time):
        """
        Release the current patient and mark the doctor as idle.
        Returns the released patient.
        """
        if self.current_patient:
            released = self.current_patient
            
            # Record execution segment for Gantt chart
            segment = {
                'patient_id': released.id,
                'start_time': released.last_execution_end,
                'end_time': current_time
            }
            self.execution_history.append(segment)
            
            # Update busy time
            self.busy_time += (current_time - released.last_execution_end)
            
            # Update patient's last execution time
            released.last_execution_end = current_time
            
            # Clear current patient
            self.current_patient = None
            self.is_idle = True
            
            return released
        return None
    
    def record_idle_time(self, start_time, end_time):
        """
        Record an idle period for this doctor.
        """
        if end_time > start_time:
            segment = {
                'patient_id': 'idle',
                'start_time': start_time,
                'end_time': end_time
            }
            self.execution_history.append(segment)
    
    def reset(self):
        """
        Reset doctor state for a new simulation run.
        """
        self.current_patient = None
        self.is_idle = True
        self.busy_time = 0
        self.execution_history = []
    
    def __str__(self):
        status = "Idle" if self.is_idle else f"Treating {self.current_patient.id}"
        return f"{self.id}: {status}"