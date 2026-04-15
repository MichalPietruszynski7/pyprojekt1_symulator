import numpy as np
from SIR import SimulationConfig_SIR, SimulationState_SIR, SimulationResult_SIR, StepRule_SIR, StepAnalyzer_SIR, FinalAnalyzer_SIR, Visualizer_SIR, Saver_SIR
from simulation import Simulation

config2=SimulationConfig_SIR(n_steps=200, beta=0.3, gamma=0.1, weight=100, height=100)
start_grid=np.zeros((config2.weight, config2.height), dtype=int)
start_grid[50][50]=1
start_state2=SimulationState_SIR(grid=start_grid, new_infections=1)
results2=SimulationResult_SIR()
step_rule2=StepRule_SIR(config2)
step_analyzer2=StepAnalyzer_SIR()
final_analyzer2=FinalAnalyzer_SIR()
visualizer2=Visualizer_SIR()
saver2=Saver_SIR()
sim2=Simulation(config2, start_state2, None, results2, step_rule2, step_analyzer2, final_analyzer2, visualizer2,saver2)
sim2.run()