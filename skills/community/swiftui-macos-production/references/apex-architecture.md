# APEX Production Polish — Architecture & Patterns (2026-05-18)

## What Was Built (WP1–WP9)
- Design System: AppTheme.swift — semantic colors, typography, spacing, animations
- Glassmorphism Components: GlassPanel (5 variants) + convenience wrappers
- Visual Effect Blur: NSViewRepresentable wrapper for macOS frosted glass
- Toast System: ToastManager + Toast, 4 severity levels, auto-dismiss
- Sidebar Navigation: NavigationSplitView with AppSection enum, collapsible
- Redesigned Views: Dashboard, Positions, Strategies, Risk, Settings, Onboarding, Live Agent, Agent Chat
- MVVM Layer: DashboardViewModel (@MainActor, @Published), StrategyEditorViewModel

## Key Architecture Decisions
1. GlassPanel wrappers store content as @escaping () -> Content closures to avoid Swift 6 generic inference failures
2. NavigationSplitView replaces old TabView for native macOS feel
3. Same-module types referenced directly (no import needed within APEX target)
4. AutonomyLevel and ExecutionMode in TradingModels for wider accessibility
5. Toast.final class skips Sendable — acceptable since toasts only exist on main thread