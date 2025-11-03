https://github.com/adsmithhh/gitrepo/blob/main/npcday.pyfrom dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
import random
import datetime
import numpy as np
import json
import pandas as pd  # optional logging

@dataclass
class Project:
    name: str
    target: float
    progress: float = 0.0

@dataclass
class NPC:
    id: int
    name: str
    mood: float
    attention: float
    anchor_weights: Dict[str, float]
    economic_stability: float
    psi_node_level: float
    psi_resistance: float
    cci: float
    anomaly_stress: float
    reserves: Dict[str, float]
    health: float
    fatigue: float
    memory: List[Dict[str, Any]]
    social_graph: Dict[int, float]
    reputation: float
    routines: Dict[str, int]
    projects: List[Project]
    behavior_output: Dict[str, Any] = field(default_factory=dict)
    money: float = field(default_factory=lambda: 0.0)
    mixed_emotions: Dict[str, float] = field(default_factory=dict)

    def attempt_food_purchase(self, economy_engine):
        food_threshold = self.config.get('npc', {}).get('resources', {}).get('purchase_thresholds', {}).get('food', 5) if hasattr(self, 'config') else 5
        if self.reserves['food'] < food_threshold:
            for food_item in ['bread', 'grain']:
                price = economy_engine.get_market_price(food_item)
                if self.money >= price:
                    self.money -= price
                    self.reserves['food'] += 1
                    economy_engine.update_resource_supply(food_item, -1)
                    economy_engine.update_resource_demand(food_item, 1)
                    economy_engine.trade_volume[food_item] += 1
                    economy_engine.total_trade_value += price
                    economy_engine.transactions_processed += 1
                    print(f"[PURCHASE] {self.name} bought 1 {food_item} for {price:.2f}")
                    break

    def compute_inputs(self, environment: Dict[str, float], social: Dict[str, float], global_state: Dict[str, Any] = None) -> None:
        # Load config defaults if available
        defaults = self.config.get('npc', {}).get('defaults', {}) if hasattr(self, 'config') else {}
        memory_cap = defaults.get('memory_cap', 10)
        food_threshold = self.config.get('npc', {}).get('resources', {}).get('purchase_thresholds', {}).get('food', 5) if hasattr(self, 'config') else 5
        reputation_increment = self.config.get('npc', {}).get('reputation_increment', 0.01) if hasattr(self, 'config') else 0.01

        self.psi_node_level += environment['psi_field'] * (1 - self.psi_resistance)
        self.psi_node_level = min(1.0, self.psi_node_level)
        if self.behavior_output.get('psi_emit', False):
            self.psi_node_level = max(0.0, min(1.0, self.psi_node_level + environment['psi_field'] * (1 - self.psi_resistance)))
        else:
            self.psi_node_level = max(0.0, self.psi_node_level * 0.98)

        self.mood += social['gossip_intensity'] - environment['symbolic_weather']
        self.anomaly_stress += environment['psi_field'] * social['task_requests']
        self.economic_stability = 0.5 * social['market_price'] + 0.5 * environment['resource_avail']

        self.mood += random.uniform(-0.05, 0.05)
        self.attention += random.uniform(-0.05, 0.05)

        if self.reserves['food'] < food_threshold or self.anomaly_stress > 10:
            self.health -= 0.1

        event = {'time': datetime.datetime.now(), 'env': environment.copy(), 'social': social.copy()}
        self.memory.append(event)
        if len(self.memory) > memory_cap:
            self.memory.pop(0)

        if global_state is not None:
            infra = global_state.get('infrastructure_status', {})
            stability = infra.get('stability', 1.0)
            self.mood -= (1.0 - stability) * 0.5
            self.anomaly_stress += (1.0 - stability) * 2.0
            pop_sanity = infra.get('population_sanity', 1.0)
            self.attention *= pop_sanity
            storm = global_state.get('storm_event', None)
            if storm is not None:
                self.mood -= storm['intensity'] * 0.2
                self.anomaly_stress += storm['intensity'] * 0.4

        try:
            with open("MixingMatrix.json", "r") as f:
                mixing_matrix = np.array(json.load(f))
            emotion_names = defaults.get('emotion_names', ["joy", "trust", "fear", "surprise", "sadness", "disgust", "anger", "anticipation"])
            for emotion in emotion_names:
                if emotion not in self.anchor_weights:
                    self.anchor_weights[emotion] = random.uniform(0.1, 0.6)
            raw_vector = np.array([self.anchor_weights.get(k, 0.0) for k in emotion_names])
            mixed_vector = np.clip(mixing_matrix @ raw_vector, 0.0, 1.0)
            self.mixed_emotions = dict(zip(emotion_names, mixed_vector))
        except Exception:
            self.mixed_emotions = {}

    def decide_actions(self) -> Dict[str, Any]:
        actions: Dict[str, Any] = {}
        weekday = datetime.datetime.now().weekday()
        reserves_are_low = self.reserves['food'] < 8 and self.reserves['money'] < 15 and self.reserves['mana'] < 8
        no_social_output = self.attention < 0.25 or self.behavior_output.get('social_interactions', 0) == 0
        high_pressure = self.anomaly_stress > 3.0 or abs(self.mood) > 2.5
        if 'market_day' in self.routines and weekday == self.routines['market_day']:
            actions['action'] = 'visit_market'
        else:
            if self.mood < -0.5 or self.reserves['food'] < 5 or self.fatigue > 5:
                actions['action'] = 'rest'
                actions['rest_hours'] = min(24, 8 + int((-self.mood) * 4) + int(self.fatigue))
            else:
                actions['action'] = 'work'
                actions['work_hours'] = min(24, int(self.reserves['mana']/10)*4)
        psi_emit = (
            self.mood > -0.2 and
            self.anomaly_stress < 5.0 and
            self.reserves['food'] > 10 and
            self.reserves['mana'] > 10 and
            self.reserves['money'] > 10 and
            self.attention > 0.3
        )
        actions['psi_emit'] = psi_emit
        actions['emit_power'] = self.psi_node_level * (2.0 if psi_emit else 0.0)
        if psi_emit and high_pressure and reserves_are_low and no_social_output:
            actions['emit_power'] = max(actions['emit_power'], self.psi_node_level * 5)
        interactions = int(self.attention * 10)
        actions['social_interactions'] = interactions
        actions['trade'] = self.economic_stability > 0.6 and self.reserves['money'] > 10
        if actions['trade']:
            actions['trade_volume'] = self.economic_stability * self.reserves['money'] * 0.1
        for proj in self.projects:
            if actions['action'] == 'work':
                proj.progress += actions.get('work_hours', 0) * 0.1
                actions[f'proj_{proj.name}_progress'] = proj.progress
        self.reputation += 0.01 * interactions
        actions['reputation'] = self.reputation
        self.behavior_output = actions
        return actions

    def end_of_day_update(self) -> None:
        self.mood *= 0.9
        self.attention = min(1.0, self.attention*0.8 + 0.2)
        self.anomaly_stress = max(0.0, self.anomaly_stress-1.0)
        if self.behavior_output.get('action') == 'work':
            self.fatigue += 1
        else:
            self.fatigue = max(0.0, self.fatigue-2)
        if self.behavior_output.get('action') == 'rest':
            self.health = min(1.0, self.health+0.1)
        if self.behavior_output.get('action') == 'work':
            self.reserves['food'] -= 1
            self.reserves['mana'] -= self.behavior_output.get('work_hours',0)*0.5
            self.reserves['money'] += self.behavior_output.get('trade_volume',0)
        else:
            self.reserves['food'] -= self.behavior_output.get('rest_hours',0)*0.5
        self.health = max(0.0, min(1.0,self.health))
        self.attention = max(0.0, min(1.0,self.attention))
