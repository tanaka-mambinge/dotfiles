# Workstation dotfiles

[Setup](#set-up-a-new-pc) · [Video](#custom-video-production) · [Other custom skills](#other-custom-skills) · [Adapted skills](#adapted-skills) · [Third-party skills](#third-party-skills)

## Set up a new PC

```sh
git clone https://github.com/tanaka-mambinge/dotfiles.git ~/.dotfiles
bash ~/.dotfiles/dotfiles.sh
```

The script sets Git identity and links zsh, agent config, skills, and user services into place. Pull to update the linked files.

## Skill inventory

103 skills in `ai-configs/skills/`. Install commands prompt for agents. Add `-g` for all projects. Private repos require access.

### Custom video production

#### Install the video production group

```sh
npx skills add https://github.com/tanaka-mambinge/dotfiles --skill \
  video-production video-project-init video-direction scene-planning storyboard cinematic-shots \
  image-gen-prefs elevenlabs-script audio-sync morph-line rive-character rive-web-export \
  rotoscope spider-verse html-render alpha-video motion-blur
```

HTML rendering requires Bun, FFmpeg, and Playwright. Install `reanimate` with `npx skills add https://github.com/NiazMorshed2007/reanimate --skill reanimate` and run its Playwright setup.

| Skill | Purpose | Install |
|---|---|---|
| [`video-production`](ai-configs/skills/video-production/SKILL.md) | Creative preferences | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill video-production` |
| [`image-gen-prefs`](ai-configs/skills/image-gen-prefs/SKILL.md) | Creative preferences | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill image-gen-prefs` |
| [`video-project-init`](ai-configs/skills/video-project-init/SKILL.md) | Planning and directing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill video-project-init` |
| [`video-direction`](ai-configs/skills/video-direction/SKILL.md) | Planning and directing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill video-direction` |
| [`scene-planning`](ai-configs/skills/scene-planning/SKILL.md) | Planning and directing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill scene-planning` |
| [`storyboard`](ai-configs/skills/storyboard/SKILL.md) | Planning and directing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill storyboard` |
| [`cinematic-shots`](ai-configs/skills/cinematic-shots/SKILL.md) | Planning and directing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill cinematic-shots` |
| [`elevenlabs-script`](ai-configs/skills/elevenlabs-script/SKILL.md) | Voice and timing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill elevenlabs-script` |
| [`audio-sync`](ai-configs/skills/audio-sync/SKILL.md) | Voice and timing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill audio-sync` |
| [`morph-line`](ai-configs/skills/morph-line/SKILL.md) | Motion and compositing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill morph-line` |
| [`rive-character`](ai-configs/skills/rive-character/SKILL.md) | Motion and compositing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill rive-character` |
| [`rive-web-export`](ai-configs/skills/rive-web-export/SKILL.md) | Motion and compositing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill rive-web-export` |
| [`rotoscope`](ai-configs/skills/rotoscope/SKILL.md) | Motion and compositing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill rotoscope` |
| [`spider-verse`](ai-configs/skills/spider-verse/SKILL.md) | Motion and compositing | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill spider-verse` |
| [`html-render`](ai-configs/skills/html-render/SKILL.md) | Rendering | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill html-render` |
| [`alpha-video`](ai-configs/skills/alpha-video/SKILL.md) | Rendering | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill alpha-video` |
| [`motion-blur`](ai-configs/skills/motion-blur/SKILL.md) | Rendering | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill motion-blur` |

### Other custom skills

| Skill | Purpose | Install |
|---|---|---|
| [`askpass`](ai-configs/skills/askpass/SKILL.md) | Workstation tools | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill askpass` |
| [`gnome-shell-extension`](ai-configs/skills/gnome-shell-extension/SKILL.md) | Workstation tools | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill gnome-shell-extension` |
| [`local-databases`](ai-configs/skills/local-databases/SKILL.md) | Workstation tools | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill local-databases` |
| [`package-version-lookup`](ai-configs/skills/package-version-lookup/SKILL.md) | Workstation tools | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill package-version-lookup` |
| [`apscheduler-background-jobs`](ai-configs/skills/apscheduler-background-jobs/SKILL.md) | Backend development | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill apscheduler-background-jobs` |
| [`fastapi-database-seeding`](ai-configs/skills/fastapi-database-seeding/SKILL.md) | Backend development | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill fastapi-database-seeding` |
| [`fastapi-model-creation`](ai-configs/skills/fastapi-model-creation/SKILL.md) | Backend development | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill fastapi-model-creation` |
| [`fastapi-route`](ai-configs/skills/fastapi-route/SKILL.md) | Backend development | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill fastapi-route` |
| [`react-component-creation`](ai-configs/skills/react-component-creation/SKILL.md) | Frontend development | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill react-component-creation` |
| [`react-data-fetching`](ai-configs/skills/react-data-fetching/SKILL.md) | Frontend development | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill react-data-fetching` |
| [`react-form-validation`](ai-configs/skills/react-form-validation/SKILL.md) | Frontend development | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill react-form-validation` |
| [`plugin-builder`](ai-configs/skills/plugin-builder/SKILL.md) | Product and design | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill plugin-builder` |
| [`rea-growth`](ai-configs/skills/rea-growth/SKILL.md) | Product and design | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill rea-growth` |
| [`ui-patterns`](ai-configs/skills/ui-patterns/SKILL.md) | Product and design | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill ui-patterns` |

### Adapted skills

Install all ten *Minimalist Entrepreneur* guides.

```sh
npx skills add https://github.com/tanaka-mambinge/dotfiles --skill \
  company-values find-community first-customers grow-sustainably marketing-plan \
  minimalist-review mvp pricing processize validate-idea
```

| Skill | Install |
|---|---|
| [`company-values`](ai-configs/skills/minimalist-entrepreneur-company-values/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill company-values` |
| [`find-community`](ai-configs/skills/minimalist-entrepreneur-find-community/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill find-community` |
| [`first-customers`](ai-configs/skills/minimalist-entrepreneur-first-customers/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill first-customers` |
| [`grow-sustainably`](ai-configs/skills/minimalist-entrepreneur-grow-sustainably/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill grow-sustainably` |
| [`marketing-plan`](ai-configs/skills/minimalist-entrepreneur-marketing-plan/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill marketing-plan` |
| [`minimalist-review`](ai-configs/skills/minimalist-entrepreneur-minimalist-review/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill minimalist-review` |
| [`mvp`](ai-configs/skills/minimalist-entrepreneur-mvp/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill mvp` |
| [`pricing`](ai-configs/skills/minimalist-entrepreneur-pricing/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill pricing` |
| [`processize`](ai-configs/skills/minimalist-entrepreneur-processize/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill processize` |
| [`validate-idea`](ai-configs/skills/minimalist-entrepreneur-validate-idea/SKILL.md) | `npx skills add https://github.com/tanaka-mambinge/dotfiles --skill validate-idea` |

### Third-party skills

| Upstream | Skills | Install |
|---|---|---|
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | [`data-visualization`](ai-configs/skills/data-visualization/SKILL.md) | `npx skills add https://github.com/anthropics/knowledge-work-plugins` |
| [resend/resend-skills](https://github.com/resend/resend-skills) | [`resend-inbound-email`](ai-configs/skills/resend-inbound-email/SKILL.md), [`resend-send-email`](ai-configs/skills/resend-send-email/SKILL.md) | `npx skills add https://github.com/resend/resend-skills` |
| [softaworks/agent-toolkit](https://github.com/softaworks/agent-toolkit) | [`mermaid-diagrams`](ai-configs/skills/mermaid-diagrams/SKILL.md) | `npx skills add https://github.com/softaworks/agent-toolkit` |
| [AlexInt/flutter-skills](https://github.com/AlexInt/flutter-skills) | [`flutter-adding-home-screen-widgets`](ai-configs/skills/flutter-adding-home-screen-widgets/SKILL.md), [`flutter-animating-apps`](ai-configs/skills/flutter-animating-apps/SKILL.md), [`flutter-architecting-apps`](ai-configs/skills/flutter-architecting-apps/SKILL.md), [`flutter-building-forms`](ai-configs/skills/flutter-building-forms/SKILL.md), [`flutter-building-layouts`](ai-configs/skills/flutter-building-layouts/SKILL.md), [`flutter-building-plugins`](ai-configs/skills/flutter-building-plugins/SKILL.md), [`flutter-caching-data`](ai-configs/skills/flutter-caching-data/SKILL.md), [`flutter-embedding-native-views`](ai-configs/skills/flutter-embedding-native-views/SKILL.md), [`flutter-handling-concurrency`](ai-configs/skills/flutter-handling-concurrency/SKILL.md), [`flutter-handling-http-and-json`](ai-configs/skills/flutter-handling-http-and-json/SKILL.md), [`flutter-implementing-navigation-and-routing`](ai-configs/skills/flutter-implementing-navigation-and-routing/SKILL.md), [`flutter-improving-accessibility`](ai-configs/skills/flutter-improving-accessibility/SKILL.md), [`flutter-interoperating-with-native-apis`](ai-configs/skills/flutter-interoperating-with-native-apis/SKILL.md), [`flutter-localizing-apps`](ai-configs/skills/flutter-localizing-apps/SKILL.md), [`flutter-managing-state`](ai-configs/skills/flutter-managing-state/SKILL.md), [`flutter-reducing-app-size`](ai-configs/skills/flutter-reducing-app-size/SKILL.md), [`flutter-setting-up-on-linux`](ai-configs/skills/flutter-setting-up-on-linux/SKILL.md), [`flutter-setting-up-on-macos`](ai-configs/skills/flutter-setting-up-on-macos/SKILL.md), [`flutter-setting-up-on-windows`](ai-configs/skills/flutter-setting-up-on-windows/SKILL.md), [`flutter-testing-apps`](ai-configs/skills/flutter-testing-apps/SKILL.md), [`flutter-theming-apps`](ai-configs/skills/flutter-theming-apps/SKILL.md), [`flutter-working-with-databases`](ai-configs/skills/flutter-working-with-databases/SKILL.md) | `npx skills add https://github.com/AlexInt/flutter-skills` |
| [android/skills](https://github.com/android/skills) | [`agp-9-upgrade`](ai-configs/skills/agp-9-upgrade/SKILL.md), [`android-cli`](ai-configs/skills/android-cli/SKILL.md), [`edge-to-edge`](ai-configs/skills/edge-to-edge/SKILL.md), [`migrate-xml-views-to-jetpack-compose`](ai-configs/skills/migrate-xml-views-to-jetpack-compose/SKILL.md), [`navigation-3`](ai-configs/skills/navigation-3/SKILL.md), [`play-billing-library-version-upgrade`](ai-configs/skills/play-billing-library-version-upgrade/SKILL.md), [`r8-analyzer`](ai-configs/skills/r8-analyzer/SKILL.md) | `npx skills add https://github.com/android/skills` |
| [anthropics/skills](https://github.com/anthropics/skills) | [`docx`](ai-configs/skills/docx/SKILL.md), [`frontend-design`](ai-configs/skills/frontend-design/SKILL.md), [`mcp-builder`](ai-configs/skills/mcp-builder/SKILL.md), [`pdf`](ai-configs/skills/pdf/SKILL.md), [`pptx`](ai-configs/skills/pptx/SKILL.md), [`xlsx`](ai-configs/skills/xlsx/SKILL.md) | `npx skills add https://github.com/anthropics/skills` |
| [cloudflare/skills](https://github.com/cloudflare/skills) | [`cloudflare`](ai-configs/skills/cloudflare/SKILL.md) | `npx skills add https://github.com/cloudflare/skills --skill cloudflare` |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | [`copywriting`](ai-configs/skills/copywriting/SKILL.md), [`seo-audit`](ai-configs/skills/seo-audit/SKILL.md) | `npx skills add https://github.com/coreyhaines31/marketingskills` |
| [github/awesome-copilot](https://github.com/github/awesome-copilot) | [`image-manipulation-image-magick`](ai-configs/skills/image-manipulation-image-magick/SKILL.md) | `npx skills add https://github.com/github/awesome-copilot` |
| [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | [`gsap-core`](ai-configs/skills/gsap-core/SKILL.md), [`gsap-frameworks`](ai-configs/skills/gsap-frameworks/SKILL.md), [`gsap-performance`](ai-configs/skills/gsap-performance/SKILL.md), [`gsap-plugins`](ai-configs/skills/gsap-plugins/SKILL.md), [`gsap-react`](ai-configs/skills/gsap-react/SKILL.md), [`gsap-scrolltrigger`](ai-configs/skills/gsap-scrolltrigger/SKILL.md), [`gsap-timeline`](ai-configs/skills/gsap-timeline/SKILL.md), [`gsap-utils`](ai-configs/skills/gsap-utils/SKILL.md) | `npx skills add https://github.com/greensock/gsap-skills` |
| [Jakubantalik/Libraries.dev](https://github.com/Jakubantalik/Libraries.dev) | [`libraries-dev`](ai-configs/skills/libraries-dev/SKILL.md) | `npx skills add https://github.com/Jakubantalik/Libraries.dev --skill libraries-dev` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | [`flutter-expert`](ai-configs/skills/flutter-expert/SKILL.md) | `npx skills add https://github.com/Jeffallan/claude-skills` |
| [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | [`motion-design`](ai-configs/skills/motion-design/SKILL.md) | `npx skills add https://github.com/LottieFiles/motion-design-skill --skill motion-design` |
| [NiazMorshed2007/reanimate](https://github.com/NiazMorshed2007/reanimate) | [`reanimate`](ai-configs/skills/reanimate/SKILL.md) | `npx skills add https://github.com/NiazMorshed2007/reanimate --skill reanimate` |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | [`impeccable`](ai-configs/skills/impeccable/SKILL.md) | `npx skills add https://github.com/pbakaus/impeccable --skill impeccable` |
| [pydantic/skills](https://github.com/pydantic/skills) | [`building-pydantic-ai-agents`](ai-configs/skills/building-pydantic-ai-agents/SKILL.md) | `npx skills add https://github.com/pydantic/skills` |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | [`remotion-best-practices`](ai-configs/skills/remotion-best-practices/SKILL.md) | `npx skills add https://github.com/remotion-dev/skills` |
| [typesafe-ai/skills](https://github.com/typesafe-ai/skills) | [`typesafe-ai`](ai-configs/skills/typesafe-ai/SKILL.md) | `npx skills add https://github.com/typesafe-ai/skills --skill typesafe-ai` |
| [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | [`agent-browser`](ai-configs/skills/agent-browser/SKILL.md), [`electron`](ai-configs/skills/electron/SKILL.md) | `npx skills add https://github.com/vercel-labs/agent-browser` |
| [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop) | [`agent-desktop`](ai-configs/skills/agent-desktop/SKILL.md) | `npx skills add https://github.com/vercel-labs/agent-desktop --skill agent-desktop` |
