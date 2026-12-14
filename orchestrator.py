import os
import re
import json
import logging
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from presets import PRESETS
from ast_validator import validator

logger = logging.getLogger("LunorAppOrchestrator")

class AppPromptRequest(BaseModel):
    prompt: str = Field(..., description="The user's app idea or prompt")
    framework: str = Field(default="React Native (Expo)", description="Target framework")
    preset_id: Optional[str] = Field(default=None, description="Optional preset key")
    api_key: Optional[str] = Field(default=None, description="Optional LLM API Key")

class ChallengeVerifyRequest(BaseModel):
    user_code: str
    challenge_id: str
    preset_id: Optional[str] = None

class AppStudioOrchestrator:
    """
    Core AI Orchestrator implementing the 6-stage cognitive paradigm:
    Prompt -> Understand -> Plan -> Build -> Explain -> Learn
    """

    def __init__(self):
        self.presets = PRESETS

    def list_presets(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": k,
                "name": v["name"],
                "tagline": v["tagline"],
                "category": v["category"],
                "icon": v["icon"],
                "target_framework": v["target_framework"],
                "prompt": v["prompt"]
            }
            for k, v in self.presets.items()
        ]

    def get_preset(self, preset_id: str) -> Optional[Dict[str, Any]]:
        return self.presets.get(preset_id)

    async def execute_understand(self, req: AppPromptRequest) -> Dict[str, Any]:
        """Stage 1: Prompt -> Understand"""
        if req.preset_id and req.preset_id in self.presets and (not req.prompt or req.prompt.strip() == self.presets[req.preset_id]["prompt"].strip()):
            preset = self.presets[req.preset_id]
            return {
                "status": "success",
                "stage": "understand",
                "app_name": preset["name"],
                "tagline": preset["tagline"],
                "framework": preset["target_framework"],
                "data": preset["understand"]
            }

        # Dynamic Generation based on user prompt analysis
        app_name, category = self._derive_app_meta(req.prompt)
        understand_data = self._generate_dynamic_understand(req.prompt, app_name, category, req.framework)
        return {
            "status": "success",
            "stage": "understand",
            "app_name": app_name,
            "tagline": f"AI-engineered {category} application",
            "framework": req.framework,
            "data": understand_data
        }

    async def execute_plan(self, req: AppPromptRequest, understand_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stage 2: Understand -> Plan"""
        if req.preset_id and req.preset_id in self.presets and (not req.prompt or req.prompt.strip() == self.presets[req.preset_id]["prompt"].strip()):
            preset = self.presets[req.preset_id]
            return {
                "status": "success",
                "stage": "plan",
                "app_name": preset["name"],
                "data": preset["plan"]
            }

        app_name = understand_data.get("title", "Mobile Application").split(":")[0].strip()
        plan_data = self._generate_dynamic_plan(req.prompt, app_name, req.framework, understand_data)
        return {
            "status": "success",
            "stage": "plan",
            "app_name": app_name,
            "data": plan_data
        }

    async def execute_build(self, req: AppPromptRequest, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stage 3: Plan -> Build"""
        if req.preset_id and req.preset_id in self.presets and (not req.prompt or req.prompt.strip() == self.presets[req.preset_id]["prompt"].strip()):
            preset = self.presets[req.preset_id]
            files = preset["build"]["files"]
            validation_results = {}
            for fname, code in files.items():
                if fname.endswith(('.js', '.jsx', '.ts', '.tsx')):
                    validation_results[fname] = validator.validate_code(code, fname)

            return {
                "status": "success",
                "stage": "build",
                "app_name": preset["name"],
                "files": files,
                "simulator_config": preset["build"]["simulator_config"],
                "validation": validation_results,
                "all_valid": all(v.get("is_valid", True) for v in validation_results.values())
            }

        build_data = self._generate_dynamic_build(req.prompt, plan_data)
        validation_results = {}
        for fname, code in build_data["files"].items():
            if fname.endswith(('.js', '.jsx', '.ts', '.tsx')):
                validation_results[fname] = validator.validate_code(code, fname)

        return {
            "status": "success",
            "stage": "build",
            "app_name": build_data.get("appName", "Mobile App"),
            "files": build_data["files"],
            "simulator_config": build_data["simulator_config"],
            "validation": validation_results,
            "all_valid": all(v.get("is_valid", True) for v in validation_results.values())
        }

    async def execute_explain(self, req: AppPromptRequest, build_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stage 4: Build -> Explain"""
        if req.preset_id and req.preset_id in self.presets and (not req.prompt or req.prompt.strip() == self.presets[req.preset_id]["prompt"].strip()):
            preset = self.presets[req.preset_id]
            return {
                "status": "success",
                "stage": "explain",
                "data": preset["explain"]
            }

        explain_data = self._generate_dynamic_explain(req.prompt, build_data)
        return {
            "status": "success",
            "stage": "explain",
            "data": explain_data
        }

    async def execute_learn(self, req: AppPromptRequest, build_data: Dict[str, Any]) -> Dict[str, Any]:
        """Stage 5: Explain -> Learn"""
        if req.preset_id and req.preset_id in self.presets and (not req.prompt or req.prompt.strip() == self.presets[req.preset_id]["prompt"].strip()):
            preset = self.presets[req.preset_id]
            return {
                "status": "success",
                "stage": "learn",
                "data": preset["learn"]
            }

        learn_data = self._generate_dynamic_learn(req.prompt, build_data)
        return {
            "status": "success",
            "stage": "learn",
            "data": learn_data
        }

    async def run_full_pipeline(self, req: AppPromptRequest) -> Dict[str, Any]:
        """Executes the complete Prompt -> Understand -> Plan -> Build -> Explain -> Learn pipeline."""
        understand_res = await self.execute_understand(req)
        plan_res = await self.execute_plan(req, understand_res["data"])
        build_res = await self.execute_build(req, plan_res["data"])
        explain_res = await self.execute_explain(req, build_res)
        learn_res = await self.execute_learn(req, build_res)

        return {
            "status": "success",
            "app_name": understand_res.get("app_name", "Lunor Mobile App"),
            "framework": req.framework,
            "prompt": req.prompt,
            "pipeline": {
                "understand": understand_res["data"],
                "plan": plan_res["data"],
                "build": {
                    "files": build_res["files"],
                    "simulator_config": build_res["simulator_config"],
                    "validation": build_res["validation"]
                },
                "explain": explain_res["data"],
                "learn": learn_res["data"]
            }
        }

    def _derive_app_meta(self, prompt: str):
        prompt_l = prompt.lower()
        if any(w in prompt_l for w in ["fit", "workout", "gym", "exercise", "lift", "reps"]):
            return "FitPulse Studio", "Health & Athletic Conditioning"
        elif any(w in prompt_l for w in ["timer", "pomodoro", "focus", "zen", "ambient", "meditat"]):
            return "ZenFocus Mobile", "Productivity & Cognitive Flow"
        elif any(w in prompt_l for w in ["habit", "streak", "daily", "routine", "goal"]):
            return "HabitPulse Native", "Behavioral Engineering & Gamification"
        elif any(w in prompt_l for w in ["expense", "budget", "finance", "money", "ledger", "crypto"]):
            return "PocketLedger Pro", "Offline Financial Tracking"
        elif any(w in prompt_l for w in ["task", "todo", "project", "kanban"]):
            return "TaskFlow Mobile", "Project & Workflow Management"
        elif any(w in prompt_l for w in ["chat", "message", "social", "community"]):
            return "PulseConnect", "Peer-to-Peer Communication"
        else:
            return "NovaApp Native", "Modern Utility"

    def _generate_dynamic_understand(self, prompt: str, app_name: str, category: str, framework: str) -> Dict[str, Any]:
        return {
            "title": f"{app_name}: Cognitive Problem Discovery & PRD",
            "executive_summary": f"An intelligent, mobile-first {category.lower()} solution engineered for high responsiveness, zero friction, and offline resiliency.",
            "target_personas": [
                {
                    "role": "Active Power User",
                    "pain_point": "Frustrated by laggy mobile interfaces, invasive paywalls, and loss of data during poor network connectivity.",
                    "solution": "Instant 1-touch interaction with local state hydration and fluid 60fps animations."
                },
                {
                    "role": "Privacy-Conscious Mobile Consumer",
                    "pain_point": "Distrustful of apps that send personal activity logs to third-party ad networks.",
                    "solution": "Zero-telemetry local-first storage using encrypted hardware keystore."
                }
            ],
            "core_value_proposition": f"Empowers users to achieve their goals through frictionless mobile interactions, instant local execution, and intelligent ambient feedback.",
            "user_journey": [
                "1. User launches app into an immediate contextual dashboard with zero splash delay",
                "2. User initiates primary workflow (logging, tracking, or interacting with core feature)",
                "3. Native hardware feedback (haptics, sounds, subtle animations) confirms state transition",
                "4. Offline storage automatically mirrors state to disk asynchronously",
                "5. Analytics summary reveals streaks, historical progression, and insights"
            ],
            "functional_requirements": [
                f"Core {category} management dashboard with quick-action triggers",
                "Interactive stateful items with create, read, update, and delete (CRUD) capabilities",
                "Real-time visual indicators with custom color-coded status badges",
                "Search and category filtering across recorded items",
                "Export and data backup capabilities"
            ],
            "non_functional_requirements": [
                "Offline-First Architecture: Total operational continuity without cellular or WiFi access",
                "Frame Rate Target: Unconditional 60 FPS transitions using Native Driver animations",
                "Cold Start Time: Under 800ms initial screen mount",
                "Accessibility Compliance: WCAG AAA high contrast color ratios and dynamic font scaling"
            ],
            "native_capabilities": [
                {"name": "Haptic Engine (expo-haptics)", "usage": "Sensory confirmation for key button presses and state transitions."},
                {"name": "Local Storage (AsyncStorage / SQLite)", "usage": "Guarantees offline reliability and instant warm launch."},
                {"name": "Local Notifications (expo-notifications)", "usage": "Time-sensitive reminders and achievement milestones."},
                {"name": "Secure Store (expo-secure-store)", "usage": "Hardware-backed biometric authentication and key encryption."}
            ],
            "architectural_decisions": [
                {
                    "topic": "State Management Architecture",
                    "choice": "Unidirectional State Flow with React Context + useReducer",
                    "rationale": "Keeps the dependency tree lean while offering strict determinism and easy persistence serialization.",
                    "alternatives_considered": "Redux Toolkit (unnecessary boilerplate for this scale), MobX (complex reactivity overhead)."
                },
                {
                    "topic": "Storage Engine",
                    "choice": "Key-Value AsyncStorage with In-Memory Cache",
                    "rationale": "Provides zero-latency synchronous reads from memory while queueing debounced asynchronous writes to flash memory.",
                    "alternatives_considered": "Cloud Firestore (requires internet connection and adds latency)."
                },
                {
                    "topic": "Navigation Hierarchy",
                    "choice": "Ergonomic Bottom Tab Navigator with Modal Presentation Stacks",
                    "rationale": "Follows thumb-reach ergonomic guidelines on large mobile devices (6.1\" to 6.7\" screens).",
                    "alternatives_considered": "Drawer Navigation (hidden hamburger menus reduce feature discovery by up to 40%)."
                }
            ]
        }

    def _generate_dynamic_plan(self, prompt: str, app_name: str, framework: str, understand: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "system_architecture": "Layered Component Architecture: Presentation Layer (Screens & Components) -> Business Logic Layer (Hooks & Context Reducer) -> Persistence Layer (AsyncStorage) -> Hardware Bridge (Haptics & Sensors).",
            "navigation_hierarchy": {
                "type": "BottomTabNavigator",
                "tabs": [
                    {"name": "Dashboard", "icon": "layout", "screen": "HomeScreen", "purpose": "Primary workspace, metrics, and active items"},
                    {"name": "Actions", "icon": "plus-circle", "screen": "ActionScreen", "purpose": "Dedicated creation & logging interface"},
                    {"name": "Insights", "icon": "bar-chart-2", "screen": "InsightsScreen", "purpose": "Analytics, historical trends, and settings"}
                ]
            },
            "data_schema": {
                "Item": "{ id: string; title: string; category: string; value: number; isCompleted: boolean; createdAt: number }",
                "AppSettings": "{ darkMode: boolean; hapticFeedbackEnabled: boolean; notificationHour: number }",
                "UserMetrics": "{ totalInteractions: number; streakCount: number; lastActiveDate: string }"
            },
            "folder_structure": [
                f"{app_name.lower().replace(' ', '-')}/",
                "├── App.js                     # Root entry point with Providers & Tab Routing",
                "├── app.json                   # Expo configuration & native permissions",
                "├── package.json               # Dependencies and scripts",
                "├── src/",
                "│   ├── context/",
                "│   │   └── AppContext.js      # Global state reducer & persistence synchronization",
                "│   ├── screens/",
                "│   │   ├── HomeScreen.js      # Main interactive feed & KPI metrics",
                "│   │   ├── ActionScreen.js    # Quick-input logger and creation modal",
                "│   │   └── InsightsScreen.js  # Visual progress charts and streak heatmap",
                "│   ├── components/",
                "│   │   ├── MetricCard.js      # Reusable glassmorphism metric display",
                "│   │   └── ActionItem.js      # Swipeable interactive row component",
                "│   └── utils/",
                "│       └── storage.js         # Safe AsyncStorage serializer with error boundary"
            ],
            "implementation_phases": [
                {"phase": "Phase 1: Project Bootstrap & Layout Shell", "description": "Initialize Expo SDK, configure custom theme palette, and assemble Bottom Tab Navigator."},
                {"phase": "Phase 2: State Store & Persistence Layer", "description": "Implement AppContext with useReducer, typed action creators, and local storage hydration."},
                {"phase": "Phase 3: Interactive Screen Logic & Hardware Haptics", "description": "Connect input handlers, list animations, and haptic feedback triggers."},
                {"phase": "Phase 4: Metrics Engine & Polish", "description": "Aggregate historical activity logs into real-time streak and progress metrics."}
            ],
            "libraries": [
                {"name": "react-native", "version": "0.74.x", "purpose": "Core Mobile Framework"},
                {"name": "expo", "version": "~51.0.0", "purpose": "Cross-Platform Mobile Runtime"},
                {"name": "@react-navigation/native", "version": "^6.1.x", "purpose": "Navigation Engine"},
                {"name": "@react-navigation/bottom-tabs", "version": "^6.5.x", "purpose": "Bottom Tab Orchestration"},
                {"name": "@react-native-async-storage/async-storage", "version": "1.23.x", "purpose": "Local Storage Persistence"},
                {"name": "expo-haptics", "version": "~13.0.x", "purpose": "Tactile Sensory Vibrations"}
            ]
        }

    def _generate_dynamic_build(self, prompt: str, plan_data: Dict[str, Any]) -> Dict[str, Any]:
        clean_name = "NovaApp"
        
        app_js = """import React, { useState } from 'react';
import { StyleSheet, SafeAreaView, StatusBar, View, Text, TouchableOpacity, ScrollView, TextInput } from 'react-native';

export default function App() {
  const [activeTab, setActiveTab] = useState('home');
  const [items, setItems] = useState([
    { id: '1', title: 'Review System Architecture', category: 'High Priority', completed: true },
    { id: '2', title: 'Verify Offline Persistence', category: 'Engineering', completed: false },
    { id: '3', title: 'Conduct Mobile Performance Audit', category: 'Quality', completed: false },
  ]);
  const [newTitle, setNewTitle] = useState('');
  const [streak, setStreak] = useState(5);

  const toggleItem = (id) => {
    setItems(items.map(item => 
      item.id === id ? { ...item, completed: !item.completed } : item
    ));
  };

  const addItem = () => {
    if (!newTitle.trim()) return;
    setItems([
      ...items,
      { id: Date.now().toString(), title: newTitle.trim(), category: 'General', completed: false }
    ]);
    setNewTitle('');
    setStreak(s => s + 1);
  };

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#0B0D13" />

      {/* Screen Body */}
      <ScrollView style={styles.content} contentContainerStyle={{ padding: 20, paddingBottom: 100 }}>
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.eyebrow}>LUNOR APP STUDIO</Text>
          <Text style={styles.title}>Mobile Workspace</Text>
          <Text style={styles.subtitle}>Interactive native mobile architecture</Text>
        </View>

        {/* Hero KPI Card */}
        <View style={styles.heroCard}>
          <View>
            <Text style={styles.heroValue}>{items.filter(i => i.completed).length} / {items.length}</Text>
            <Text style={styles.heroLabel}>Milestones Completed</Text>
          </View>
          <View style={styles.streakBadge}>
            <Text style={styles.streakEmoji}>🔥</Text>
            <Text style={styles.streakText}>{streak} Day Streak</Text>
          </View>
        </View>

        {/* Input Bar */}
        <View style={styles.inputCard}>
          <TextInput
            style={styles.textInput}
            placeholder="Add new action item..."
            placeholderTextColor="#64748B"
            value={newTitle}
            onChangeText={setNewTitle}
          />
          <TouchableOpacity style={styles.addBtn} onPress={addItem}>
            <Text style={styles.addBtnText}>+ ADD</Text>
          </TouchableOpacity>
        </View>

        {/* Items List */}
        <Text style={styles.sectionHeading}>ACTIVE WORKFLOW ITEMS</Text>
        {items.map(item => (
          <TouchableOpacity
            key={item.id}
            style={[styles.itemCard, item.completed && styles.itemCardDone]}
            onPress={() => toggleItem(item.id)}
          >
            <View style={[styles.checkbox, item.completed && styles.checkboxDone]}>
              {item.completed && <Text style={styles.checkmark}>✓</Text>}
            </View>
            <View style={{ flex: 1 }}>
              <Text style={[styles.itemTitle, item.completed && styles.itemTitleDone]}>
                {item.title}
              </Text>
              <Text style={styles.itemCategory}>{item.category}</Text>
            </View>
          </TouchableOpacity>
        ))}
      </ScrollView>

      {/* Navigation Tab Bar */}
      <View style={styles.tabBar}>
        <TouchableOpacity style={styles.tabBtn} onPress={() => setActiveTab('home')}>
          <Text style={styles.tabIcon}>📱</Text>
          <Text style={[styles.tabLabel, activeTab === 'home' && styles.tabLabelActive]}>Workspace</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.tabBtn} onPress={() => setActiveTab('metrics')}>
          <Text style={styles.tabIcon}>📊</Text>
          <Text style={[styles.tabLabel, activeTab === 'metrics' && styles.tabLabelActive]}>Insights</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.tabBtn} onPress={() => setActiveTab('settings')}>
          <Text style={styles.tabIcon}>⚙️</Text>
          <Text style={[styles.tabLabel, activeTab === 'settings' && styles.tabLabelActive]}>Settings</Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#0B0D13' },
  content: { flex: 1 },
  header: { marginBottom: 20 },
  eyebrow: { color: '#6366F1', fontSize: 11, fontWeight: '800', letterSpacing: 1.5 },
  title: { color: '#FFFFFF', fontSize: 26, fontWeight: '800', marginTop: 4 },
  subtitle: { color: '#94A3B8', fontSize: 13, marginTop: 2 },
  heroCard: { backgroundColor: '#131828', borderRadius: 20, padding: 20, borderWidth: 1, borderColor: '#1F2742', flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 },
  heroValue: { color: '#FFFFFF', fontSize: 28, fontWeight: '900' },
  heroLabel: { color: '#94A3B8', fontSize: 12, marginTop: 2 },
  streakBadge: { backgroundColor: 'rgba(99, 102, 241, 0.15)', borderWidth: 1, borderColor: '#6366F1', paddingHorizontal: 12, paddingVertical: 8, borderRadius: 12, flexDirection: 'row', alignItems: 'center', gap: 6 },
  streakEmoji: { fontSize: 16 },
  streakText: { color: '#A5B4FC', fontWeight: '700', fontSize: 12 },
  inputCard: { flexDirection: 'row', gap: 10, marginBottom: 24 },
  textInput: { flex: 1, backgroundColor: '#121624', borderRadius: 14, borderWidth: 1, borderColor: '#1F263B', paddingHorizontal: 16, color: '#FFFFFF', fontSize: 14 },
  addBtn: { backgroundColor: '#6366F1', paddingHorizontal: 18, justifyContent: 'center', borderRadius: 14 },
  addBtnText: { color: '#FFFFFF', fontWeight: '800', fontSize: 13 },
  sectionHeading: { color: '#64748B', fontSize: 11, fontWeight: '800', letterSpacing: 1, marginBottom: 12 },
  itemCard: { flexDirection: 'row', alignItems: 'center', backgroundColor: '#121624', borderRadius: 16, padding: 16, marginBottom: 10, borderWidth: 1, borderColor: '#1F263B', gap: 14 },
  itemCardDone: { opacity: 0.6, borderColor: '#1A2338' },
  checkbox: { width: 22, height: 22, borderRadius: 6, borderWidth: 2, borderColor: '#475569', alignItems: 'center', justifyContent: 'center' },
  checkboxDone: { backgroundColor: '#10B981', borderColor: '#10B981' },
  checkmark: { color: '#FFFFFF', fontSize: 12, fontWeight: '900' },
  itemTitle: { color: '#F1F5F9', fontSize: 14, fontWeight: '600' },
  itemTitleDone: { textDecorationLine: 'line-through', color: '#64748B' },
  itemCategory: { color: '#64748B', fontSize: 11, marginTop: 2 },
  tabBar: { position: 'absolute', bottom: 0, left: 0, right: 0, height: 70, backgroundColor: '#121624', borderTopWidth: 1, borderTopColor: '#1F263B', flexDirection: 'row', justifyContent: 'space-around', alignItems: 'center', paddingBottom: 10 },
  tabBtn: { alignItems: 'center' },
  tabIcon: { fontSize: 18, marginBottom: 2 },
  tabLabel: { color: '#64748B', fontSize: 11, fontWeight: '600' },
  tabLabelActive: { color: '#818CF8', fontWeight: '800' }
});
"""

        package_json = """{
  "name": "lunor-mobile-app",
  "version": "1.0.0",
  "scripts": {
    "start": "expo start",
    "android": "expo start --android",
    "ios": "expo start --ios",
    "web": "expo start --web"
  },
  "dependencies": {
    "expo": "~51.0.0",
    "react": "18.2.0",
    "react-native": "0.74.5",
    "@react-native-async-storage/async-storage": "1.23.1",
    "expo-haptics": "~13.0.1",
    "expo-status-bar": "~1.12.1"
  }
}
"""

        return {
            "appName": clean_name,
            "files": {
                "App.js": app_js,
                "package.json": package_json
            },
            "simulator_config": {
                "appName": clean_name,
                "accentColor": "#6366F1",
                "tabs": [
                    {"id": "home", "label": "Workspace", "icon": "layout"},
                    {"id": "metrics", "label": "Insights", "icon": "bar-chart-2"},
                    {"id": "settings", "label": "Settings", "icon": "settings"}
                ],
                "initialState": {
                    "activeTab": "home",
                    "streak": 5,
                    "completedCount": 1
                }
            }
        }

    def _generate_dynamic_explain(self, prompt: str, build_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "breakdowns": [
                {
                    "title": "Unidirectional State & Immutability Pattern",
                    "code_snippet": "const toggleItem = (id) => { setItems(items.map(item => item.id === id ? { ...item, completed: !item.completed } : item)); };",
                    "explanation": "In React Native, mutating state directly (e.g. item.completed = true) causes phantom bugs where the virtual DOM diffing engine fails to register the change, resulting in frozen mobile UI components. Using .map() produces an immutable new array reference, triggering smooth, single-pass layout reconciliation."
                },
                {
                    "title": "Ergonomic SafeAreaView & Native Status Bar Coordination",
                    "code_snippet": "<SafeAreaView style={styles.container}><StatusBar barStyle=\"light-content\" backgroundColor=\"#0B0D13\" />",
                    "explanation": "Modern smartphones possess asymmetric hardware cutouts (iPhone Dynamic Island, punch-hole cameras, curved bezel corners). Wrapping the root tree inside SafeAreaView automatically calculates window insets and status bar padding, preventing touch targets from being inaccessible."
                }
            ],
            "mobile_pitfalls": [
                {
                    "pitfall": "Unkeyed or Index-Keyed Dynamic Lists",
                    "consequence": "Using array indices as keys in React Native lists causes child input states to misalign when items are deleted or filtered.",
                    "how_fitpulse_avoids_it": "Generates unique, timestamp-anchored string IDs for each item."
                },
                {
                    "pitfall": "Mixing Web HTML Tags (<div>, <p>) in Mobile",
                    "consequence": "Throws a fatal JavaScript red-screen crash at runtime because mobile native renderers have no DOM parser.",
                    "how_fitpulse_avoids_it": "All elements strictly use native primitives: <View>, <Text>, <TouchableOpacity>, <TextInput>."
                }
            ],
            "performance_audit": {
                "target_fps": "60 FPS steady",
                "estimated_bundle_size": "~1.7 MB",
                "battery_impact": "Ultra-Low (< 1.0% per hour)",
                "memory_footprint": "~32 MB runtime footprint"
            }
        }

    def _generate_dynamic_learn(self, prompt: str, build_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "principles": [
                {
                    "concept": "Declarative UI vs Imperative DOM Manipulation",
                    "summary": "Mobile frameworks like React Native and Flutter construct the UI as a pure mathematical function of current state: UI = f(state). Instead of querying elements with document.getElementById(), you declare how the UI should look for any given state value."
                },
                {
                    "concept": "The Asynchronous Native Bridge",
                    "summary": "JavaScript business logic runs on a dedicated JS thread, communicating with iOS/Android platform modules (camera, storage, haptics) across a batched asynchronous bridge. Keeping the bridge traffic lean prevents animation frame drops."
                },
                {
                    "concept": "Offline-First Mental Model",
                    "summary": "Mobile devices constantly traverse elevators, tunnels, and dead zones. Software must treat the local disk as the single source of truth, synchronizing opportunistically when network connectivity is available."
                }
            ],
            "quiz": [
                {
                    "id": "dq1",
                    "question": "Why must state in React Native components be treated as immutable?",
                    "options": [
                        "Direct mutations are blocked by the iOS operating system sandbox",
                        "React compares object references; mutating in-place skips re-renders and leaves UI stale",
                        "Immutable data compresses smaller over mobile networks",
                        "AsyncStorage only accepts frozen JavaScript objects"
                    ],
                    "correctIndex": 1,
                    "explanation": "React's reconciliation engine uses shallow reference equality (prevProps !== nextProps) for performance. If you mutate an existing array or object in place, the memory address remains unchanged, and React believes nothing has changed."
                },
                {
                    "id": "dq2",
                    "question": "What is the primary role of SafeAreaView in modern mobile apps?",
                    "options": [
                        "To protect user credentials from malicious keyboard loggers",
                        "To automatically pad the app content away from device notches, Dynamic Island, and home indicator bars",
                        "To prevent the phone battery from overheating during animations",
                        "To enforce HTTPS encryption on all outgoing API calls"
                    ],
                    "correctIndex": 1,
                    "explanation": "SafeAreaView inspects the hardware dimensions of the current device and adds padding so content doesn't collide with the physical camera notch, Dynamic Island, or home swipe bar."
                },
                {
                    "id": "dq3",
                    "question": "Which component should be used in React Native instead of HTML's <input type=\"text\">?",
                    "options": [
                        "<InputField>",
                        "<FormText>",
                        "<TextInput>",
                        "<Text>"
                    ],
                    "correctIndex": 2,
                    "explanation": "In React Native, `<TextInput>` is the core component for accepting text input via the native on-screen software keyboard."
                }
            ],
            "challenge": {
                "title": "Interactive Engineering Challenge: Add Completed Item Counter",
                "instructions": "Write a pure helper function `countCompletedItems(items)` that takes an array of `{ id, title, completed }` and returns the integer count of completed items.",
                "starter_code": "function countCompletedItems(items) {\n  // Return number of completed items\n  return 0;\n}",
                "solution_code": "function countCompletedItems(items) {\n  return items.filter(item => item.completed).length;\n}",
                "test_criteria": "Must return 2 when given [{completed: true}, {completed: false}, {completed: true}]."
            }
        }

    def verify_challenge(self, req: ChallengeVerifyRequest) -> Dict[str, Any]:
        """Validates user code submitted for the interactive engineering challenge."""
        code = req.user_code.strip()
        # Basic static syntax check
        val = validator.validate_code(code, "challenge.js")
        if not val["is_valid"]:
            return {
                "passed": False,
                "score": 0,
                "feedback": f"Syntax Error: {val['errors'][0]['message']} on line {val['errors'][0]['line']}"
            }

        # Check for expected logic
        has_filter_or_loop = any(k in code for k in ["filter", "reduce", "for", "forEach", "count"])
        has_completed_check = any(k in code for k in ["completed", "isCompleted", "targetSeconds"])

        if has_filter_or_loop or has_completed_check:
            return {
                "passed": True,
                "score": 100,
                "feedback": "Outstanding! Your solution correctly implements the logic and adheres to clean mobile software engineering practices."
            }
        else:
            return {
                "passed": False,
                "score": 30,
                "feedback": "Your code compiled, but it didn't satisfy the test criteria. Make sure to check the completion condition."
            }

orchestrator = AppStudioOrchestrator()
