from oscilator import SimulationConfig_Oscillator, SimulationState_Oscillator, SimulationResult_Oscillator, StepRule_Oscillator, StepAnalyzer_Oscillator, FinalAnalyzer_Oscillator, Visualizer_Oscillator, Saver_Oscillator
from simulation import Simulation

config1=SimulationConfig_Oscillator(n_steps=10000,dt=0.01,m=2,k=10, c=0.1)
start_state1=SimulationState_Oscillator(position=1, velocity=0.0)
results1=SimulationResult_Oscillator()
step_rule1=StepRule_Oscillator(config1)
step_analyzer1=StepAnalyzer_Oscillator(config1)
final_analyzer1=FinalAnalyzer_Oscillator()
saver1=Saver_Oscillator()
visualizer1=Visualizer_Oscillator()
sim1=Simulation(config1, start_state1, None, results1, step_rule1, step_analyzer1, final_analyzer1, visualizer1, saver1)
sim1.run()