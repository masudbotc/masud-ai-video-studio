# Testing Checklist

## Authentication
- [ ] Sign up with valid email and password
- [ ] Sign in with an existing account
- [ ] Show validation errors for weak passwords
- [ ] Handle case when the user already exists

## Create Video Flow
- [ ] Text-to-video mode loads correctly
- [ ] URL-to-video mode accepts valid public URLs
- [ ] Blog-to-video mode accepts supported article content
- [ ] Script editor updates character count
- [ ] Generate script action produces storyboard output
- [ ] Validate blank or invalid text input

## Editing
- [ ] Scene list displays correctly
- [ ] Each scene has a duration and visual prompt
- [ ] Timeline controls can be modified
- [ ] Subtitle content can be edited
- [ ] Music and volume settings are visible

## Rendering
- [ ] Demo mode shows clear `setup required` messaging when AI services are missing
- [ ] Export options include 720p / 1080p / 4K when supported
- [ ] Download button appears after generation completes
- [ ] Failed jobs show meaningful retry guidance

## UI
- [ ] Mobile layout remains usable
- [ ] Sidebar nav works across breakpoints
- [ ] Project cards and tables display cleanly
- [ ] Empty states are clear and friendly

## Usage / Billing
- [ ] Free plan counters show available credits
- [ ] Over-limit actions show clear warnings
- [ ] Plans remain clearly labeled as free vs paid
