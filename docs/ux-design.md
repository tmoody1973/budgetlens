# Budget Explorer UX Wireframes & Interface Design

## Design System

### Color Palette

```
Primary Colors:
- Primary Blue: #2563EB (Trust, Government)
- Primary Green: #059669 (Money, Growth)
- Accent Orange: #F59E0B (Highlights, CTAs)

Neutral Colors:
- Dark Gray: #1F2937 (Text)
- Medium Gray: #6B7280 (Secondary Text)
- Light Gray: #F3F4F6 (Backgrounds)
- White: #FFFFFF (Cards, Panels)

Semantic Colors:
- Success: #10B981
- Warning: #F59E0B
- Error: #EF4444
- Info: #3B82F6
```

### Typography

```
Headings: Inter, Bold
- H1: 36px / 2.25rem
- H2: 30px / 1.875rem
- H3: 24px / 1.5rem
- H4: 20px / 1.25rem

Body: Inter, Regular
- Large: 18px / 1.125rem
- Normal: 16px / 1rem
- Small: 14px / 0.875rem

Code/Data: JetBrains Mono, Regular
- Normal: 14px / 0.875rem
```

---

## 1. Landing Page Wireframe

```
┌─────────────────────────────────────────────────────────────┐
│  [Logo] Budget Explorer                    [Login] [Sign Up]│
├─────────────────────────────────────────────────────────────┤
│                                                               │
│              Understand Your Civic Budget                    │
│         Make sense of government spending with AI            │
│                                                               │
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│   │   Citizen    │  │   Student    │  │  Journalist  │     │
│   │              │  │              │  │              │     │
│   │ Understand   │  │  Learn about │  │ Investigate  │     │
│   │ tax spending │  │  budgets     │  │  stories     │     │
│   │              │  │              │  │              │     │
│   └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                               │
│                    [Get Started →]                           │
│                                                               │
│   ┌─────────────────────────────────────────────────────┐   │
│   │  Featured Budgets                                    │   │
│   │  ┌──────────┐  ┌──────────┐  ┌──────────┐          │   │
│   │  │Milwaukee │  │ Chicago  │  │  Austin  │          │   │
│   │  │County    │  │   City   │  │   City   │          │   │
│   │  │  2026    │  │   2026   │  │   2026   │          │   │
│   │  └──────────┘  └──────────┘  └──────────┘          │   │
│   └─────────────────────────────────────────────────────┘   │
│                                                               │
│   How It Works:                                              │
│   1. Select your local budget                                │
│   2. Ask questions in plain language                         │
│   3. Get AI-powered insights and visualizations              │
│   4. Generate podcasts to learn on the go                    │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Main Interface Layout (Desktop)

```
┌─────────────────────────────────────────────────────────────────────────┐
│ [Logo] Budget Explorer    [Milwaukee County 2026 ▼]    [Profile] [Help] │
├────────────────┬─────────────────────────────────────┬──────────────────┤
│                │                                      │                  │
│  Budget List   │        Chat Interface               │  Visualization   │
│                │                                      │     Panel        │
│  ┌──────────┐ │  ┌────────────────────────────────┐ │  ┌────────────┐ │
│  │Milwaukee │ │  │ AI: Hello! I'm your budget     │ │  │            │ │
│  │County    │ │  │ assistant. What would you like │ │  │   Chart    │ │
│  │2026      │ │  │ to know?                       │ │  │   Area     │ │
│  │          │ │  └────────────────────────────────┘ │  │            │ │
│  │Operating │ │                                      │  │            │ │
│  │Capital   │ │  ┌────────────────────────────────┐ │  └────────────┘ │
│  └──────────┘ │  │ User: How much is spent on     │ │                  │
│                │  │ parks?                         │ │  ┌────────────┐ │
│  ┌──────────┐ │  └────────────────────────────────┘ │  │ Key Stats  │ │
│  │Chicago   │ │                                      │  │            │ │
│  │City      │ │  ┌────────────────────────────────┐ │  │ Total: $1B │ │
│  │2026      │ │  │ AI: Milwaukee County allocates │ │  │ Depts: 24  │ │
│  │          │ │  │ $45M to Parks & Recreation...  │ │  │ Pages: 847 │ │
│  └──────────┘ │  └────────────────────────────────┘ │  └────────────┘ │
│                │                                      │                  │
│  ┌──────────┐ │  [Type your question here...]       │  [Generate     │ │
│  │Austin    │ │  [🎤] [📎]                   [Send] │   Podcast]     │ │
│  │City      │ │                                      │                  │
│  │2026      │ │  Suggested Questions:                │                  │
│  └──────────┘ │  • Where does my property tax go?   │                  │
│                │  • Compare to last year             │                  │
│  [+ Add New]  │  • Show largest departments         │                  │
│                │                                      │                  │
├────────────────┴─────────────────────────────────────┴──────────────────┤
│  [About] [Privacy] [Terms] [Contact]                                     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Main Interface Layout (Mobile)

```
┌─────────────────────────────┐
│ ☰  Budget Explorer    👤    │
├─────────────────────────────┤
│                             │
│  Milwaukee County 2026  ▼   │
│                             │
├─────────────────────────────┤
│                             │
│  ┌─────────────────────────┐│
│  │ AI: Hello! What would   ││
│  │ you like to know?       ││
│  └─────────────────────────┘│
│                             │
│  ┌─────────────────────────┐│
│  │ User: How much is       ││
│  │ spent on parks?         ││
│  └─────────────────────────┘│
│                             │
│  ┌─────────────────────────┐│
│  │ AI: Milwaukee County    ││
│  │ allocates $45M to       ││
│  │ Parks & Recreation...   ││
│  │                         ││
│  │ [View Chart ↗]          ││
│  └─────────────────────────┘│
│                             │
│  Suggested:                 │
│  • Where does my tax go?    │
│  • Compare to last year     │
│                             │
├─────────────────────────────┤
│ [Type your question...]     │
│ [🎤] [📊] [🎙️]      [Send] │
└─────────────────────────────┘

Swipe up for visualizations ↑
```

---

## 4. Admin Dashboard Wireframe

```
┌─────────────────────────────────────────────────────────────────────┐
│ [Logo] Budget Explorer Admin                    [Admin] [Logout]    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  Dashboard Overview                                                  │
│                                                                       │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐   │
│  │  Total     │  │ Processing │  │   Active   │  │   Total    │   │
│  │  Budgets   │  │   Queue    │  │   Users    │  │  Queries   │   │
│  │            │  │            │  │            │  │            │   │
│  │     12     │  │      3     │  │    1,247   │  │   45,892   │   │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘   │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Upload New Budget                                [+ Upload] │   │
│  ├──────────────────────────────────────────────────────────────┤   │
│  │                                                               │   │
│  │  ┌─────────────────────────────────────────────────────┐    │   │
│  │  │  Drag & drop PDF here or click to browse           │    │   │
│  │  │                                                      │    │   │
│  │  │              [📄 Select File]                       │    │   │
│  │  └─────────────────────────────────────────────────────┘    │   │
│  │                                                               │   │
│  │  Budget Information:                                         │   │
│  │  Jurisdiction: [________________]                            │   │
│  │  Year:         [____]                                        │   │
│  │  Type:         [Operating ▼]                                 │   │
│  │  Total Amount: [$___________]                                │   │
│  │                                                               │   │
│  │                              [Cancel] [Upload & Process]     │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                       │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  Recent Budgets                                              │   │
│  ├──────────────────────────────────────────────────────────────┤   │
│  │  Name              Status      Uploaded    Actions           │   │
│  ├──────────────────────────────────────────────────────────────┤   │
│  │  Milwaukee 2026    ✓ Ready     Oct 15     [Edit] [Delete]   │   │
│  │  Chicago 2026      ⏳ Processing Oct 18   [View Status]      │   │
│  │  Austin 2026       ✓ Ready     Oct 10     [Edit] [Delete]   │   │
│  │  Denver 2025       ✓ Ready     Sep 28     [Edit] [Delete]   │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 5. Document Processing Status Screen

```
┌─────────────────────────────────────────────────────────────┐
│  Processing: Milwaukee County 2026 Budget                   │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Step 1: Uploading to storage              ✓ Done   │   │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Step 2: Processing with LLMWhisperer      ⏳ 65%   │   │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │   │
│  │  Processing page 234 of 847...                      │   │
│  │  Estimated time remaining: 3 minutes                │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Step 3: Generating embeddings             Pending  │   │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Step 4: Storing in vector database        Pending  │   │
│  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  Processing Details:                                         │
│  • File size: 24.5 MB                                       │
│  • Pages: 847                                               │
│  • Mode: Form (optimized for budget documents)              │
│  • Started: Oct 19, 2025 at 4:30 PM                        │
│                                                               │
│                                    [Cancel Processing]       │
└─────────────────────────────────────────────────────────────┘
```

---

## 6. Podcast Generation Interface

```
┌─────────────────────────────────────────────────────────────┐
│  Generate Podcast                                    [Close] │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Create an audio podcast about this budget                   │
│                                                               │
│  Topic Selection:                                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  ○ Full Budget Overview                             │   │
│  │  ○ Specific Department: [Select ▼]                  │   │
│  │  ○ Budget Changes from Last Year                    │   │
│  │  ● Custom Topic                                     │   │
│  │                                                      │   │
│  │  [Tell me about education spending and why it       │   │
│  │   increased this year]                              │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  Podcast Length:                                             │
│  ○ Short (5 min)   ● Medium (10 min)   ○ Long (15 min)     │
│                                                               │
│  Voice Options:                                              │
│  Host A: [Female - Professional ▼]                          │
│  Host B: [Male - Conversational ▼]                          │
│                                                               │
│                              [Preview Outline] [Generate]    │
│                                                               │
├─────────────────────────────────────────────────────────────┤
│  Recent Podcasts:                                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  🎙️ Milwaukee 2026 Overview        Oct 18  [Play]   │   │
│  │  🎙️ Parks Budget Deep Dive         Oct 15  [Play]   │   │
│  │  🎙️ Education Spending Analysis    Oct 12  [Play]   │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 7. Podcast Player Interface

```
┌─────────────────────────────────────────────────────────────┐
│  Now Playing                                         [Close] │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Milwaukee County 2026 Budget Overview                       │
│  Generated on Oct 19, 2025                                   │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                                                      │   │
│  │                    🎙️                               │   │
│  │                                                      │   │
│  │              ⏮️    ⏸️    ⏭️                         │   │
│  │                                                      │   │
│  │  ━━━━━━━━━━━━━━━━━━●━━━━━━━━━━━━━━━━━━━━━━━━━━━  │   │
│  │  3:24                                        10:15  │   │
│  │                                                      │   │
│  │  Speed: [1.0x ▼]        Volume: [▂▃▅▆▇]           │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  Chapters:                                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  ✓ 0:00 - Introduction                              │   │
│  │  ✓ 1:15 - Total Budget Overview                     │   │
│  │  ● 3:24 - Major Spending Categories (Current)       │   │
│  │    5:45 - Year-over-Year Changes                    │   │
│  │    8:10 - Community Impact                          │   │
│  │    9:30 - Key Takeaways                             │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  [View Transcript] [Download MP3] [Share]                   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 8. Visualization Panel States

### Empty State
```
┌──────────────────────┐
│  Visualizations      │
├──────────────────────┤
│                      │
│      📊              │
│                      │
│  Ask questions to    │
│  see charts and      │
│  visualizations      │
│                      │
│  [Suggested Charts]  │
│                      │
└──────────────────────┘
```

### Chart Display
```
┌──────────────────────┐
│  Parks Spending      │
│  [Export ▼]          │
├──────────────────────┤
│                      │
│  ┌────────────────┐ │
│  │    Bar Chart   │ │
│  │                │ │
│  │  ▓▓▓▓▓         │ │
│  │  ▓▓▓▓▓▓▓▓      │ │
│  │  ▓▓▓▓▓▓▓▓▓▓    │ │
│  │  2024 2025 2026│ │
│  └────────────────┘ │
│                      │
│  Key Insights:       │
│  • 15% increase      │
│  • $45M total        │
│  • Above average     │
│                      │
│  [Ask about this]    │
└──────────────────────┘
```

### Multiple Charts
```
┌──────────────────────┐
│  Budget Analysis     │
│  [1/3] [←] [→]       │
├──────────────────────┤
│                      │
│  ┌────────────────┐ │
│  │  Pie Chart     │ │
│  │                │ │
│  │     ◐          │ │
│  │                │ │
│  └────────────────┘ │
│                      │
│  Spending by Dept.   │
│  • Public Safety 35% │
│  • Health 25%        │
│  • Transport 20%     │
│  • Other 20%         │
│                      │
│  [View Details]      │
└──────────────────────┘
```

---

## Key UX Patterns

### 1. Progressive Disclosure
- Start with simple interface
- Reveal advanced features as needed
- Collapsible panels for optional content

### 2. Real-time Feedback
- Typing indicators during agent thinking
- Progress bars for long operations
- Streaming text responses

### 3. Contextual Help
- Suggested questions based on context
- Tooltips on hover
- Inline help text

### 4. Error States
- Clear error messages
- Suggested recovery actions
- Retry mechanisms

### 5. Loading States
- Skeleton screens
- Progress indicators
- Estimated time remaining

### 6. Empty States
- Helpful illustrations
- Clear next actions
- Example content

---

## Responsive Breakpoints

```
Mobile:     < 768px   (Single column, stacked)
Tablet:     768-1024px (Two columns, collapsible sidebar)
Desktop:    > 1024px   (Three columns, full layout)
Wide:       > 1440px   (Wider panels, more spacing)
```

---

## Accessibility Features

- **Keyboard Navigation**: Full keyboard support
- **Screen Readers**: ARIA labels and roles
- **Color Contrast**: WCAG AA compliant
- **Focus Indicators**: Clear focus states
- **Text Scaling**: Supports up to 200% zoom
- **Alt Text**: All images have descriptive alt text
- **Captions**: Podcast transcripts available

---

## Animation & Transitions

```css
/* Smooth transitions */
transition: all 0.3s ease;

/* Fade in */
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

/* Slide up */
@keyframes slideUp {
  from { transform: translateY(20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

/* Typing indicator */
@keyframes typing {
  0%, 100% { opacity: 0.3; }
  50% { opacity: 1; }
}
```

---

## Component Library (shadcn/ui)

### Primary Components
- **Button**: Primary, Secondary, Ghost, Outline
- **Input**: Text, Number, Search
- **Select**: Dropdown, Multi-select
- **Card**: Container for content sections
- **Dialog**: Modal overlays
- **Sheet**: Slide-in panels
- **Toast**: Notifications
- **Progress**: Progress bars
- **Tabs**: Tab navigation
- **Accordion**: Collapsible sections

### Custom Components
- **ChatMessage**: Message bubbles
- **BudgetCard**: Budget selection cards
- **ChartContainer**: Visualization wrapper
- **PodcastPlayer**: Audio player
- **StatusIndicator**: Processing status
- **AgentIndicator**: Shows which agent is responding

