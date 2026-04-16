from abc import ABC, abstractmethod

class StepRule(ABC):
    @abstractmethod
    def step(self, state):
        pass

class StepAnalyzer(ABC):
    @abstractmethod
    def analyze(self, state):
        pass

class FinalAnalyzer(ABC):
    @abstractmethod
    def step_list(self, state, result, statistics):
        pass
    @abstractmethod
    def f_analyze(self, result):
        pass

class Visualizer(ABC):
    @abstractmethod
    def visualize(self, state):
        pass

class Saver(ABC):
    @abstractmethod
    def save(self, config, statistics):
        pass

class Simulation():
    def __init__(self, config, start_state, final_stats, results, step_rule, step_analyzer, final_analyzer, visualizer, saver):
        self.config=config
        self.start_state=start_state
        self.final_stats=final_stats
        self.results=results
        self.step_rule=step_rule
        self.step_analyzer=step_analyzer
        self.final_analyzer=final_analyzer
        self.visualizer=visualizer
        self.saver=saver
    def run(self):
        results=self.results
        state=self.start_state
        statistics=self.step_analyzer.analyze(state)
        self.final_analyzer.step_list(state, results, statistics)
        for i in range(self.config.n_steps-1):
            state=self.step_rule.step(state)
            statistics=self.step_analyzer.analyze(state)
            self.final_analyzer.step_list(state, results, statistics)
        self.final_stats=self.final_analyzer.f_analyze(results)
        self.visualizer.visualize(results, self.config, self.final_stats)
        self.saver.save(self.config, self.final_stats)
        

