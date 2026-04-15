import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass, field
from simulation import   StepRule, StepAnalyzer, FinalAnalyzer, Visualizer, Saver

@dataclass
class SimulationConfig_Oscillator:
    n_steps: int = 1000
    dt: float = 0.01
    k: float = 1.0  
    m: float = 1.0
    c: float = 0.0  
    
@dataclass
class SimulationState_Oscillator:
    step_index: int = 0
    time: float = 0.0
    position: float = 0.0
    velocity: float = 0.0

@dataclass
class StepStatistics_Oscillator:
    kinetic_energy: float
    potential_energy: float
    energy_balance: float

@dataclass
class FinalStatistics_Oscillator:
    max_position: float
    max_velocity: float
    final_energy: float
    mean_energy: float
    

@dataclass
class SimulationResult_Oscillator:
    final_state: SimulationState_Oscillator=None
    final_statistics: FinalStatistics_Oscillator=None
    step_states: list[SimulationState_Oscillator]=field(default_factory=list)
    step_statistics: list[StepStatistics_Oscillator]=field(default_factory=list)

class StepRule_Oscillator(StepRule):
    def __init__(self, config):
        self.k = config.k
        self.m = config.m
        self.c = config.c
        self.dt = config.dt
    def step(self, state):

        
        x, v = state.position, state.velocity
        a = (-self.k * x - self.c * v) / self.m  
        new_v = v + a * self.dt
        new_x = x + new_v * self.dt
        return SimulationState_Oscillator(
            step_index=state.step_index + 1,
            time=state.time + self.dt,
            position=new_x,
            velocity=new_v
        )
    
class StepAnalyzer_Oscillator(StepAnalyzer):
    def __init__(self, config):
        self.k = config.k
        self.m = config.m
        self.c = config.c
    def analyze(self, state):
        x, v = state.position, state.velocity
        kinetic_energy = 0.5 * self.m * v**2
        potential_energy = 0.5 * self.k * x**2
        energy_balance = kinetic_energy + potential_energy
        return StepStatistics_Oscillator(
            kinetic_energy=kinetic_energy,
            potential_energy=potential_energy,
            energy_balance=energy_balance
        )
    
class FinalAnalyzer_Oscillator(FinalAnalyzer):
    def step_list(self, state, result, statistics):
        result.step_states.append(state)
        result.step_statistics.append(statistics)
    def f_analyze(self, result):
        max_position = np.max([s.position for s in result.step_states])
        max_velocity = np.max([s.velocity for s in result.step_states])
        final_energy = result.step_statistics[-1].energy_balance
        mean_energy = np.mean([s.energy_balance for s in result.step_statistics])
        return FinalStatistics_Oscillator(
            max_position=max_position,
            max_velocity=max_velocity,
            final_energy=final_energy,
            mean_energy=mean_energy
        )
        

class Visualizer_Oscillator(Visualizer):
    def visualize(self, results, config, final_stats):
        self.results=results
        self.final_stats=final_stats
        position=[i.position for i in self.results.step_states]
        velocity=[i.velocity for i in self.results.step_states]
        energy=[i.energy_balance for i in self.results.step_statistics]
        self.config=config
        time_line=np.arange(0, self.config.dt*self.config.n_steps, self.config.dt)


        plt.figure(figsize=(10, 10))
        plt.subplot(2, 2, 1)
        plt.plot(time_line, position)
        plt.title('Position vs Time')
        plt.xlabel('Time (s)')
        plt.ylabel('Position (m)')
        
        plt.subplot(2, 2, 2)
        plt.plot(time_line, velocity)
        plt.title('Velocity vs Time')
        plt.xlabel('Time (s)')
        plt.ylabel('Velocity (m/s)')
        
        plt.subplot(2,2,3)
        plt.plot(time_line, energy)
        plt.title("Energy vs Time")
        plt.xlabel('Time (s)')
        plt.ylabel('Energy (J)')

        plt.subplot(2,2,4)
        plt.plot(position, velocity)
        plt.title("Position vs Velocity")
        plt.xlabel('Velocity (m/s)')
        plt.ylabel('Position (m)')

        plt.tight_layout()
        plt.savefig('Wizualizacja_symulacji.png')
        plt.show()
        print(f"Max Position: {self.final_stats.max_position:.2f} m")
        print(f"Max Velocity: {self.final_stats.max_velocity:.2f} m/s")
        print(f"Final Energy: {self.final_stats.final_energy:.2f} J")
        print(f"Mean Energy: {self.final_stats.mean_energy:.2f} J")

class Saver_Oscillator(Saver):
    def save(self,config, statistics):
        with open('Wyniki_symulacji.txt', "w", encoding="utf-8") as plik:
            plik.write(f'Number of Steps: {config.n_steps}')
            plik.write('\n')
            plik.write(f'Time Step: {config.dt}')
            plik.write('\n')
            plik.write(f'Spring Constant: {config.k}')
            plik.write('\n')
            plik.write(f'Mass: {config.m}')
            plik.write('\n')
            plik.write(f'Damping Coefficient: {config.c}')
            plik.write('\n')
            plik.write(f'Max Position: {statistics.max_position:.2f} m')
            plik.write('\n')
            plik.write(f'Max Velocity: {statistics.max_velocity:.2f} m/s')
            plik.write('\n')
            plik.write(f'Final Energy: {statistics.final_energy:.2f} J')
            plik.write('\n')
            plik.write(f'Mean Energy: {statistics.mean_energy:.2f} J')
            plik.write('\n')


