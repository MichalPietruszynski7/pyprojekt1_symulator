import numpy as np
import matplotlib.pyplot as plt
from dataclasses import dataclass, field
from matplotlib.animation import FuncAnimation
from IPython.display import HTML, display
from IPython import get_ipython
from simulation import   StepRule, StepAnalyzer, FinalAnalyzer, Visualizer, Saver

@dataclass
class SimulationConfig_SIR:
    n_steps: int = 1000
    beta: float = 0.3
    gamma: float = 0.1
    weight: int = 100
    height: int = 100

@dataclass
class SimulationState_SIR:
    step_index: int = 0
    grid: np.ndarray = field(default_factory=lambda: np.zeros((100, 100), dtype=int))
    new_infections: int=1

@dataclass
class StepStatistics_SIR:
    n_susceptible: int
    n_infected: int
    n_recovered: int

@dataclass
class FinalStatistics_SIR:
    peak_infected: int
    max_infected_step_index: int
    total_infected: int
    final_recovered: int
    end_time_step_index: int

@dataclass
class SimulationResult_SIR:
    final_state: SimulationState_SIR=None
    final_statistics: FinalStatistics_SIR=None
    step_states: list[SimulationState_SIR]=field(default_factory=list)
    step_statistics: list[StepStatistics_SIR]=field(default_factory=list)

class StepRule_SIR(StepRule):
    def __init__(self, config ):
        self.gamma=config.gamma
        self.beta=config.beta
        self.weight=config.weight
        self.height=config.height
    def step(self, state):
        new_grid=np.zeros((self.weight,self.height), dtype=int)
        ni=0
        for i in range(self.weight):
            for j in range(self.height):
                u=0
                if state.grid[i][j]==0:
                    new_grid[i][j]=0
                    if state.grid[(i+1)%self.weight][j]==1 :
                        if np.random.rand()<self.beta:
                            new_grid[i][j]=1
                            ni+=1
                            u=1
                    if state.grid[i][(j+1)%self.height]==1 :
                        if np.random.rand()<self.beta and u==0:
                            new_grid[i][j]=1
                            ni+=1
                            u=1
                    if state.grid[(i-1)%self.weight][j]==1 :
                        if np.random.rand()<self.beta and u==0:
                            new_grid[i][j]=1
                            ni+=1
                            u=1
                    if state.grid[i][(j-1)%self.height]==1 :
                        if np.random.rand()<self.beta and u==0:
                            new_grid[i][j]=1
                            ni+=1
                            u=1
                if state.grid[i][j]==1:
                    new_grid[i][j]=1
                    if np.random.rand()<self.gamma:
                        new_grid[i][j]=2
                if state.grid[i][j]==2:
                    new_grid[i][j]=2
        return SimulationState_SIR(
            step_index=state.step_index+1,
            grid=new_grid,
            new_infections=ni
        )
        
class StepAnalyzer_SIR(StepAnalyzer):
    def analyze(self, state):
        S=0
        I=0
        R=0
        for i in state.grid:
            for j in i:
                if j == 0:
                    S+=1
                if j == 1:
                    I+=1
                if j ==2:
                    R+=1
        return StepStatistics_SIR(
            n_susceptible = S,
            n_infected = I ,
            n_recovered = R)
               
class FinalAnalyzer_SIR(FinalAnalyzer):
    def step_list(self, state, result, statistics):
        result.step_states.append(state)
        result.step_statistics.append(statistics)
    def f_analyze(self, result):
        peak_infected = np.max([s.n_infected for s in result.step_statistics])
        max_infected_step_index = np.argmax([s.n_infected for s in result.step_statistics])
        total_infected = np.sum([s.new_infections for s in result.step_states])
        final_recovered = result.step_statistics[len(result.step_statistics)-1].n_recovered
        j=0
        end_time_step_index=None
        n_infected_list=[s.n_infected for s in result.step_statistics]
        for i in n_infected_list:
            if i==0:
                end_time_step_index=j
                break
            j+=1

        return FinalStatistics_SIR(
            peak_infected=peak_infected,
            max_infected_step_index=max_infected_step_index,
            total_infected=total_infected,
            final_recovered=final_recovered,
            end_time_step_index=end_time_step_index
        )


class Visualizer_SIR(Visualizer):
    def visualize(self, results, config, final_stats):
        self.results=results
        self.final_stats=final_stats
        infected=[i.n_infected for i in self.results.step_statistics]
        recovered=[i.n_recovered for i in self.results.step_statistics]
        new_infections=[i.new_infections for i in self.results.step_states]
        self.config=config
        time_line=[i.step_index for i in self.results.step_states]
        plt.figure(figsize=(10, 10))
        plt.subplot(2, 2, 1)
        plt.plot(time_line, infected)
        plt.title('Infected vs Time')
        plt.xlabel('Time (s)')
        plt.ylabel('Infected Count')
        
        plt.subplot(2, 2, 2)
        plt.plot(time_line, recovered)
        plt.title('Recovered vs Time')
        plt.xlabel('Time (s)')
        plt.ylabel('Recovery Count')
        
        plt.subplot(2,2,3)
        plt.plot(time_line, new_infections)
        plt.title("New Infections vs Time")
        plt.xlabel('Time (s)')
        plt.ylabel('Number of Infections')

        plt.subplot(2,2,4)
        plt.plot(infected, recovered)
        plt.title("Infected vs Recovered")
        plt.xlabel('Infected Count')
        plt.ylabel('Recovered Count')
        plt.tight_layout()
        plt.savefig("Wizualizacja_symulacji.png")

        plt.figure(figsize=(20, 5))
        plt.subplot(1,3,1)
        plt.imshow(self.results.step_states[0].grid, cmap='viridis', vmin=0, vmax=2)
        plt.title("Initial State of the Grid")
        plt.colorbar(ticks=[0, 1, 2], label='State (0=Susceptible, 1=Infected, 2=Recovered)')
        
        plt.subplot(1,3,2)
        plt.imshow(self.results.step_states[max(0, self.final_stats.max_infected_step_index-1)].grid, cmap='viridis', vmin=0, vmax=2)
        plt.title(f"State of the Grid at Peak Infection (Step {self.final_stats.max_infected_step_index})")
        plt.colorbar(ticks=[0, 1, 2], label='State (0=Susceptible, 1=Infected, 2=Recovered)')
        
        plt.subplot(1,3,3)
        plt.imshow(self.results.step_states[-1].grid, cmap='viridis', vmin=0, vmax=2)
        plt.title("Final State of the Grid")
        plt.colorbar(ticks=[0, 1, 2], label='State (0=Susceptible, 1=Infected, 2=Recovered)')
        plt.savefig("Wizualizacja_symulacji_grid.png")




        print(f"Peak Infected: {self.final_stats.peak_infected}")
        print(f"Max Infected Step Index: {self.final_stats.max_infected_step_index}")
        print(f"Total Infected: {self.final_stats.total_infected}")
        print(f"Final Recovered: {self.final_stats.final_recovered}")
        print(f"End Time Step Index: {self.final_stats.end_time_step_index}")

        fig, ax = plt.subplots(figsize=(6, 6))
        image = ax.imshow(self.results.step_states[0].grid, cmap='viridis', vmin=0, vmax=2)
        ax.set_title('SIR Simulation - Step 0')
        
        
        def update(frame_idx):
            image.set_data(self.results.step_states[frame_idx].grid)
            ax.set_title(f'SIR Simulation - Step {frame_idx}')
            return (image,)
        
        anim = FuncAnimation(
            fig,
            update,
            frames=len(self.results.step_states),
            interval=100,
            blit=False,
            repeat=True
        )

        ip = get_ipython()
        in_notebook = ip is not None and ip.__class__.__name__ == "ZMQInteractiveShell"
        if in_notebook:
            display(HTML(anim.to_jshtml()))
            plt.close(fig)
        else:
            plt.show()

class Saver_SIR(Saver):
    def save(self, config, statistics):
        with open('Wyniki_symulacji.txt', "w", encoding="utf-8") as file:
            file.write(f'Number of Steps: {config.n_steps}\n')
            file.write(f'Infection Rate (beta): {config.beta}\n')
            file.write(f'Recovery Rate (gamma): {config.gamma}\n')
            file.write(f'Weight: {config.weight}\n')
            file.write(f'Height: {config.height}\n')
            file.write(f'Peak Infected: {statistics.peak_infected}\n')
            file.write(f'Max Infected Step Index: {statistics.max_infected_step_index}\n')
            file.write(f'Total Infected: {statistics.total_infected}\n')
            file.write(f'Final Recovered: {statistics.final_recovered}\n')
            file.write(f'End Time Step Index: {statistics.end_time_step_index}\n')




