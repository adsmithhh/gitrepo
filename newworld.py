"""
INTEGRATED AUTONOMOUS SYSTEM EXECUTOR (Symbolic 7-Zone Version)
===============================================================
Combines NPC daily behavior, storm systems, and infrastructure resistance
with autonomous time interval execution capabilities.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from npcday import NPC, Project  # Use enhanced NPC class
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import time
import argparse
import json
from dataclasses import dataclass, field

# --- PATCH: Upgraded Zone Definitions (7 Zones with Pressure, Symbolic Roles) ---
ZONE_TYPES = [
    "Verdant Basin",
    "Echo Hollow",
    "Ashen Spires",
    "Sunveil Expanse",
    "Hollow Meridian",
    "Fractline Enclave",
    "Dustchant Plateau"
]

ZONE_ROLES = {
    "Verdant Basin": "agriculture",
    "Echo Hollow": "trade_hub",
    "Ashen Spires": "starved_city",
    "Sunveil Expanse": "trade_hub",
    "Hollow Meridian": "symbolic_conflict",
    "Fractline Enclave": "starved_city",
    "Dustchant Plateau": "agriculture"
}

SYMBOLIC_ROUTES = [
    ("Dustchant Plateau", "Verdant Basin"),
    ("Verdant Basin", "Echo Hollow"),
    ("Echo Hollow", "Ashen Spires"),
    ("Ashen Spires", "Fractline Enclave"),
    ("Sunveil Expanse", "Echo Hollow"),
    ("Sunveil Expanse", "Hollow Meridian"),
    ("Hollow Meridian", "Fractline Enclave")
]

PRESSURE_LEVELS = {
    "Verdant Basin": 0.2,
    "Echo Hollow": 0.7,
    "Ashen Spires": 0.6,
    "Sunveil Expanse": 0.4,
    "Hollow Meridian": 0.8,
    "Fractline Enclave": 0.5,
    "Dustchant Plateau": 0.3
}

zone_graph = {zone: [] for zone in ZONE_TYPES}
for a, b in SYMBOLIC_ROUTES:
    zone_graph[a].append(b)
    zone_graph[b].append(a)

@dataclass
class Zone:
    name: str
    zone_type: str
    zone_role: str = "generic"
    food_supply: float = 0.0
    food_decay_rate: float = 0.05
    pressure: float = 0.0
    npcs: list = field(default_factory=list)

    def produce_food(self, production_rate: float):
        self.food_supply += production_rate

    def decay_food(self):
        spoiled = self.food_supply * self.food_decay_rate
        self.food_supply -= spoiled
        self.food_supply = max(0.0, self.food_supply)
        return spoiled

    def transfer_food(self, target_zone, amount: float):
        amount = min(amount, self.food_supply)
        self.food_supply -= amount
        target_zone.food_supply += amount

def create_symbolic_zones():
    return {
        z: Zone(
            name=z,
            zone_type=z,
            zone_role=ZONE_ROLES.get(z, "generic"),
            pressure=PRESSURE_LEVELS.get(z, 0.0)
        ) for z in ZONE_TYPES
    }

def apply_symbolic_drift(npc, graph, drift_chance=0.03):
    import random
    if npc.zone_type in graph and random.random() < drift_chance:
        connected = graph[npc.zone_type]
        if connected:
            npc.zone_type = random.choice(connected)

class AutonomousSystemManager:
    """Manages autonomous execution of integrated NPC-Storm-Infrastructure system (7 zones)"""

    def __init__(self, population_size=1000, simulation_days=30, show_plots=False, verbose=False, use_omega_field=False):
        self.population_size = population_size
        self.simulation_days = simulation_days
        self.show_plots = show_plots
        self.verbose = verbose
        self.current_day = 0
        self.use_omega_field = use_omega_field

        self.ZONE_TYPES = ZONE_TYPES
        self.zone_graph = zone_graph
        self.zones = create_symbolic_zones()

        self.NPC_TIERS = {
            0: "Base-Reactive",
            1: "Symbol-Loaded",
            2: "Recursion-Reflective",
            3: "Faction-Linked",
            4: "DSP Camouflaged",
            -1: "Null-Zone Resonant"
        }

        class SIL:
            def __init__(self, slv=0, isf=0, dfr=0):
                self.SLV = slv
                self.ISF = isf
                self.DFR = dfr
        self.SIL = SIL

        self.delivery_npcs = []
        self.delivery_assignments = {}

        self.npcs = self.create_npc_population()

        # System state tracking
        self.daily_data = []
        self.storm_events = []
        self.infrastructure_status = {
            'stability': 1.0,
            'population_sanity': 1.0,
            'storm_resistance': 1.0
        }

        # Environmental parameters
        self.environment = {
            'psi_field': 0.3,
            'resource_avail': 0.8,
            'symbolic_weather': 0.1
        }

        # Social parameters
        self.social = {
            'gossip_intensity': 0.1,
            'task_requests': 2,
            'market_price': 0.7
        }

        if self.use_omega_field:
            from omega_field_dynamics import OmegaAnchor
            self.omega_anchor = OmegaAnchor()

    def create_npc_population(self):
        """Create diverse NPC population with zone/tier/SIL assignment"""
        npcs = []
        delivery_npc_count = max(1, int(self.population_size * 0.05))
        delivery_npc_ids = set(np.random.choice(range(self.population_size), delivery_npc_count, replace=False))
        for i in range(self.population_size):
            tier_keys = list(self.NPC_TIERS.keys())
            tier = tier_keys[i % len(tier_keys)]
            zone_type = self.ZONE_TYPES[i % len(self.ZONE_TYPES)]
            sil = self.SIL(
                slv=np.random.uniform(0.0, 1.0),
                isf=np.random.uniform(0.0, 1.0),
                dfr=np.random.uniform(0.0, 1.0)
            )
            npc = NPC(
                id=i,
                name=f"NPC_{i:04d}",
                mood=np.random.normal(0.0, 0.3),
                attention=np.random.uniform(0.2, 0.8),
                anchor_weights={'fear': np.random.uniform(0.1, 0.5), 'hope': np.random.uniform(0.3, 0.9)},
                economic_stability=np.random.uniform(0.3, 0.9),
                psi_node_level=np.random.uniform(0.1, 0.6),
                psi_resistance=np.random.uniform(0.0, 0.4),
                cci=np.random.uniform(0.2, 0.8),
                anomaly_stress=np.random.uniform(0.0, 0.2),
                reserves={'food': np.random.uniform(10, 50), 'money': np.random.uniform(20, 100), 'mana': np.random.uniform(10, 50)},
                health=1.0,
                fatigue=0.0,
                memory=[],
                social_graph={},
                reputation=np.random.uniform(0.2, 0.8),
                routines={'market_day': np.random.randint(0, 7)},
                projects=[Project(name='Farm', target=100.0)],
                behavior_output={}
            )
            npc.zone_type = zone_type
            npc.tier = tier
            npc.sil = sil
            self.zones[zone_type].npcs.append(npc)
            if i in delivery_npc_ids:
                npc.role = 'delivery'
                self.delivery_npcs.append(npc)
            else:
                npc.role = 'normal'
            npcs.append(npc)
        # Assign delivery routes (using symbolic routes)
        route_pairs = SYMBOLIC_ROUTES
        for idx, npc in enumerate(self.delivery_npcs):
            from_zone, to_zone = route_pairs[idx % len(route_pairs)]
            self.delivery_assignments[npc.id] = (from_zone, to_zone)
        return npcs

    def update_environment(self):
        """Update environmental conditions based on NPC collective behavior"""
        total_psi_emission = sum(npc.psi_node_level for npc in self.npcs if npc.behavior_output.get('psi_emit', False))
        min_psi = 0.05
        for npc in self.npcs:
            if npc.psi_node_level < min_psi:
                if self.verbose:
                    print(f"[WARNING] NPC {npc.id} psi_node_level below threshold: {npc.psi_node_level}. Resetting to {min_psi}.")
                npc.psi_node_level = min_psi
        prev_psi_field = self.environment['psi_field']
        psi_field_value = max(min_psi, min(1.0, (total_psi_emission / (self.population_size * 0.5)) * 0.98))
        self.environment['psi_field'] = psi_field_value
        if self.verbose:
            print(f"[DEBUG] Global psi_field set to: {self.environment['psi_field']} (prev: {prev_psi_field})")
        avg_mood = np.mean([npc.mood for npc in self.npcs])
        self.environment['symbolic_weather'] = max(0.0, -avg_mood * 0.5 + 0.2)
        total_trade = sum(npc.behavior_output.get('trade_volume', 0) for npc in self.npcs)
        self.environment['resource_avail'] = min(1.0, 0.5 + total_trade / (self.population_size * 100))

    def check_storm_conditions(self):
        active_emitters = len([npc for npc in self.npcs if npc.behavior_output.get('psi_emit', False)])
        avg_emit_power = np.mean([npc.behavior_output.get('emit_power', 0) for npc in self.npcs if npc.behavior_output.get('psi_emit', False)]) if active_emitters > 0 else 0
        collective_psychic_force = active_emitters * avg_emit_power
        storm_threshold = 400
        if collective_psychic_force > storm_threshold:
            return True, collective_psychic_force
        return False, collective_psychic_force

    def execute_storm_event(self, intensity):
        storm_data = {
            'day': self.current_day,
            'intensity': intensity,
            'affected_npcs': 0,
            'infrastructure_damage': 0
        }
        affected_count = 0
        for npc in self.npcs:
            if np.random.random() < 0.3:
                npc.mood -= intensity * 0.1
                npc.anomaly_stress += intensity * 0.2
                affected_count += 1
        storm_data['affected_npcs'] = affected_count
        base_damage = intensity * 0.01
        infrastructure_damage = base_damage * (1 - self.infrastructure_status['storm_resistance'])
        self.infrastructure_status['stability'] -= infrastructure_damage * 0.8
        self.infrastructure_status['population_sanity'] -= infrastructure_damage * 1.2
        storm_data['infrastructure_damage'] = infrastructure_damage
        repair_rate = 0.05
        self.infrastructure_status['stability'] += repair_rate
        self.infrastructure_status['population_sanity'] += repair_rate * 0.8
        for key in self.infrastructure_status:
            self.infrastructure_status[key] = max(0.0, min(1.0, self.infrastructure_status[key]))
        self.storm_events.append(storm_data)
        if self.verbose:
            print(f"⚡ STORM EVENT on Day {self.current_day}")
            print(f"   Intensity: {intensity:.2f}")
            print(f"   Affected NPCs: {affected_count}/{self.population_size}")
            print(f"   Infrastructure Damage: {infrastructure_damage:.3f}")
            print()

    def execute_daily_cycle(self):
        day_start = time.time()
        active_traders = len([npc for npc in self.npcs if npc.behavior_output.get('trade', False)])
        self.social['market_price'] = min(1.0, 0.5 + active_traders / (self.population_size * 0.5))
        total_social_interactions = sum(npc.behavior_output.get('social_interactions', 0) for npc in self.npcs)
        self.social['gossip_intensity'] = min(0.5, total_social_interactions / (self.population_size * 10))
        # --- Zone Production, Decay, and Storage ---
        for zone in self.zones.values():
            total_demand = sum(npc.reserves['food'] for npc in zone.npcs)
            # Economic role logic
            if zone.zone_role == "agriculture":
                production_rate = total_demand * (1.3 + zone.pressure)
            elif zone.zone_role == "trade_hub":
                production_rate = total_demand * (0.2 + zone.pressure * 0.5)
            elif zone.zone_role == "starved_city":
                production_rate = 0.0
            elif zone.zone_role == "symbolic_conflict":
                production_rate = total_demand * (0.5 + zone.pressure)
            else:
                production_rate = total_demand * (1.0 + zone.pressure * 0.5)
            zone.produce_food(production_rate)
            zone.decay_food()
        # Symbolic drift for NPCs
        for npc in self.npcs:
            apply_symbolic_drift(npc, self.zone_graph)
        # Process each NPC
        collective_stats = {
            'working': 0,
            'resting': 0,
            'trading': 0,
            'psi_emitting': 0,
            'total_reserves': {'food': 0.0, 'money': 0.0, 'mana': 0.0},
            'avg_mood': 0,
            'avg_stress': 0
        }
        for npc in self.npcs:
            global_state = {
                'infrastructure_status': self.infrastructure_status.copy(),
                'storm_event': self.storm_events[-1] if self.storm_events and self.storm_events[-1]['day'] == self.current_day else None,
                'current_day': self.current_day
            }
            npc.compute_inputs(self.environment, self.social, global_state)
            npc.decide_actions()
            # Tier-based food usage
            if hasattr(npc, 'tier'):
                if npc.tier == -1:
                    npc.reserves['food'] = 0
                elif npc.tier == 0:
                    npc.reserves['food'] -= 1.5
                    if npc.reserves['food'] < 0:
                        npc.behavior_output['degraded'] = True
                elif npc.tier == 1:
                    npc.reserves['food'] -= 1.2
                    if npc.reserves['food'] < 0.5:
                        npc.behavior_output['psi_blur'] = True
                elif npc.tier == 2:
                    npc.reserves['food'] -= 0.8
                    if npc.behavior_output.get('suppress_hunger', False):
                        npc.reserves['food'] -= 0.2
                elif npc.tier == 3:
                    npc.reserves['food'] -= 0.4
                    npc.behavior_output['symbolic_food'] = True
                elif npc.tier == 4:
                    if npc.behavior_output.get('realspace_engaged', False):
                        npc.reserves['food'] -= 0.2
                    else:
                        npc.behavior_output['hunger_symbolic'] = True
            # Zone-based food logic
            if hasattr(npc, 'zone_type'):
                if npc.zone_type == "Ashen Spires":
                    npc.reserves['food'] -= 0.2
                elif npc.zone_type == "Echo Hollow":
                    npc.reserves['food'] -= 0.1
            # SIL-based food logic
            if hasattr(npc, 'sil'):
                if npc.sil.DFR > 0.7:
                    npc.reserves['food'] -= 0.5
                if npc.sil.ISF > 0.7:
                    npc.reserves['food'] -= 0.2
            npc.end_of_day_update()
            if npc.behavior_output.get('action') == 'work':
                collective_stats['working'] += 1
            else:
                collective_stats['resting'] += 1
            if npc.behavior_output.get('trade', False):
                collective_stats['trading'] += 1
            if npc.behavior_output.get('psi_emit', False):
                collective_stats['psi_emitting'] += 1
            for res_type in collective_stats['total_reserves']:
                collective_stats['total_reserves'][res_type] += npc.reserves.get(res_type, 0.0)
            collective_stats['avg_mood'] += npc.mood
            collective_stats['avg_stress'] += npc.anomaly_stress
        # --- Delivery NPCs: Inter-zone food transfer ---
        for npc in self.delivery_npcs:
            from_zone_name, to_zone_name = self.delivery_assignments.get(npc.id, (None, None))
            if from_zone_name and to_zone_name:
                from_zone = self.zones[from_zone_name]
                to_zone = self.zones[to_zone_name]
                from_zone_total_need = sum(n.reserves['food'] for n in from_zone.npcs)
                to_zone_total_need = sum(n.reserves['food'] for n in to_zone.npcs)
                surplus = from_zone.food_supply - from_zone_total_need
                deficit = to_zone_total_need - to_zone.food_supply
                delivery_amount = min(max(0.0, surplus), 10.0) if surplus > 5 and deficit > 0 else 0.0
                if delivery_amount > 0:
                    from_zone.transfer_food(to_zone, delivery_amount)
                    npc.behavior_output['delivery_task'] = True
                    npc.behavior_output['delivery_amount'] = delivery_amount
                else:
                    npc.behavior_output['delivery_task'] = False
        collective_stats['avg_mood'] /= self.population_size
        collective_stats['avg_stress'] /= self.population_size
        self.update_environment()
        storm_occurred, psychic_force = self.check_storm_conditions()
        if storm_occurred:
            self.execute_storm_event(psychic_force / 1000)
        day_data = {
            'day': self.current_day,
            'working_npcs': collective_stats['working'],
            'resting_npcs': collective_stats['resting'],
            'trading_npcs': collective_stats['trading'],
            'psi_emitting_npcs': collective_stats['psi_emitting'],
            'total_reserves_food': collective_stats['total_reserves']['food'],
            'total_reserves_money': collective_stats['total_reserves']['money'],
            'total_reserves_mana': collective_stats['total_reserves']['mana'],
            'avg_mood': collective_stats['avg_mood'],
            'avg_stress': collective_stats['avg_stress'],
            'psychic_force': psychic_force,
            'storm_occurred': storm_occurred,
            'infrastructure_stability': self.infrastructure_status['stability'],
            'population_sanity': self.infrastructure_status['population_sanity'],
            'psi_field': self.environment['psi_field'],
            'symbolic_weather': self.environment['symbolic_weather'],
            'resource_availability': self.environment['resource_avail']
        }
        self.daily_data.append(day_data)
        if self.current_day % 5 == 0 and self.verbose:
            execution_time = time.time() - day_start
            print(f"📅 Day {self.current_day} Complete ({execution_time:.3f}s)")
            print(f"   Working: {collective_stats['working']}, Trading: {collective_stats['trading']}")
            print(f"   Avg Mood: {collective_stats['avg_mood']:.3f}, Psi Force: {psychic_force:.1f}")
            print(f"   Infrastructure: {self.infrastructure_status['stability']:.3f}")
            print()

    def run_autonomous_simulation(self):
        if self.verbose:
            print("🚀 STARTING AUTONOMOUS SYSTEM EXECUTION")
            print(f"Population: {self.population_size} NPCs")
            print(f"Duration: {self.simulation_days} days")
            print("=" * 50)
            print()
        start_time = time.time()
        for day in range(self.simulation_days):
            self.current_day = day
            self.execute_daily_cycle()
        total_time = time.time() - start_time
        if self.verbose:
            print("🎯 SIMULATION COMPLETE")
            print(f"Total execution time: {total_time:.2f} seconds")
            print(f"Average time per day: {total_time/self.simulation_days:.3f} seconds")
            print()
        self.generate_final_report()

    def generate_final_report(self):
        df = pd.DataFrame(self.daily_data)
        print("📊 FINAL SYSTEM ANALYSIS")
        print("=" * 30)
        storm_count = len(self.storm_events)
        storm_frequency = storm_count / self.simulation_days
        print(f"Storm Events: {storm_count}")
        print(f"Storm Frequency: {storm_frequency:.3f} per day")
        final_stability = self.infrastructure_status['stability']
        min_stability = df['infrastructure_stability'].min()
        print(f"Final Infrastructure Stability: {final_stability:.3f}")
        print(f"Minimum Stability Reached: {min_stability:.3f}")
        final_avg_mood = df['avg_mood'].iloc[-1]
        final_total_food = df['total_reserves_food'].iloc[-1]
        final_total_money = df['total_reserves_money'].iloc[-1]
        final_total_mana = df['total_reserves_mana'].iloc[-1]
        print(f"Final Average Mood: {final_avg_mood:.3f}")
        print(f"Final Total Food: {final_total_food:.0f}")
        print(f"Final Total Money: {final_total_money:.0f}")
        print(f"Final Total Mana: {final_total_mana:.0f}")
        if storm_frequency < 0.1 and min_stability > 0.7:
            status = "HIGHLY STABLE ✅"
        elif storm_frequency < 0.2 and min_stability > 0.5:
            status = "MODERATELY STABLE ⚠️"
        else:
            status = "UNSTABLE ❌"
        print(f"System Status: {status}")
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        df.to_csv(f'autonomous_system_results_{timestamp}.csv', index=False)
        if self.storm_events:
            storm_df = pd.DataFrame(self.storm_events)
            storm_df.to_csv(f'storm_events_log_{timestamp}.csv', index=False)
        print("\n💾 Data exported:")
        print(f"- autonomous_system_results_{timestamp}.csv")
        print(f"- storm_events_log_{timestamp}.csv")
        self.create_system_visualization(df)

    def create_system_visualization(self, df):
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Autonomous System Execution Results', fontsize=16)
        ax1.plot(df['day'], df['working_npcs'], 'g-', label='Working', alpha=0.7)
        ax1.plot(df['day'], df['trading_npcs'], 'b-', label='Trading', alpha=0.7)
        ax1.plot(df['day'], df['psi_emitting_npcs'], 'r-', label='Psi Emitting', alpha=0.7)
        ax1.set_title('Daily Population Activity')
        ax1.set_xlabel('Day')
        ax1.set_ylabel('NPC Count')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax2.plot(df['day'], df['infrastructure_stability'], 'purple', label='Infrastructure', alpha=0.8)
        ax2.plot(df['day'], df['population_sanity'], 'orange', label='Population Sanity', alpha=0.8)
        ax2.plot(df['day'], df['avg_mood'] + 1, 'cyan', label='Avg Mood (offset)', alpha=0.6)
        ax2.set_title('System Health Metrics')
        ax2.set_xlabel('Day')
        ax2.set_ylabel('Health Level')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax3.plot(df['day'], df['psychic_force'], 'm-', alpha=0.7, label='Psychic Force')
        storm_days = df[df['storm_occurred']]['day']
        storm_forces = df[df['storm_occurred']]['psychic_force']
        ax3.scatter(storm_days, storm_forces, c='red', s=50, alpha=0.8, label='Storm Events')
        ax3.axhline(y=400, color='red', linestyle='--', alpha=0.5, label='Storm Threshold')
        ax3.set_title('Psychic Force & Storm Events')
        ax3.set_xlabel('Day')
        ax3.set_ylabel('Psychic Force')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        ax4.plot(df['day'], df['psi_field'], 'red', alpha=0.7, label='Psi Field')
        ax4.plot(df['day'], df['symbolic_weather'], 'blue', alpha=0.7, label='Symbolic Weather')
        ax4.plot(df['day'], df['resource_availability'], 'green', alpha=0.7, label='Resources')
        ax4.set_title('Environmental Conditions')
        ax4.set_xlabel('Day')
        ax4.set_ylabel('Level')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        plt.tight_layout()
        plt.savefig(f'autonomous_system_visualization_{timestamp}.png', dpi=300, bbox_inches='tight')
        if self.show_plots:
            plt.show()
        if self.verbose:
            print(f"📊 Visualization saved as 'autonomous_system_visualization_{timestamp}.png'")

def main():
    parser = argparse.ArgumentParser(description="Run Autonomous NPC Simulation (Symbolic 7-Zone)")
    parser.add_argument('--simulation_days', type=int, default=30, help='Number of simulation days')
    parser.add_argument('--population_size', type=int, default=1000, help='Number of NPCs')
    parser.add_argument('--show_plots', action='store_true', help='Show plots after simulation')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose logging')
    args = parser.parse_args()
    print("🔄 INITIALIZING AUTONOMOUS SYSTEM MANAGER (7 Zones)")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    manager = AutonomousSystemManager(
        population_size=args.population_size,
        simulation_days=args.simulation_days,
        show_plots=args.show_plots,
        verbose=args.verbose
    )
    manager.run_autonomous_simulation()
    print("\n✅ AUTONOMOMOUS EXECUTION COMPLETE!")
    print("All systems executed accordingly with time interval autonomy.")

if __name__ == "__main__":
    main()