import { BookOpen, CheckCircle2, Clapperboard, Mic2, Sparkles, WandSparkles } from 'lucide-react';

export type IslamicScene = {
  id: number;
  title: string;
  duration: number;
  visual: string;
  caption: string;
};

const storyScript = `শিরোনাম: ছোট্ট আমানের সততার পরীক্ষা

বর্ণনাকারী: এক সুন্দর সকালে ছোট্ট আমান স্কুলে যাচ্ছিল।
বর্ণনাকারী: পথের পাশে সে একটি মানিব্যাগ দেখতে পেল।
আমান: আহা! এখানে একটি মানিব্যাগ পড়ে আছে!
বর্ণনাকারী: আমান মানিব্যাগটি তুলে দেখল, ভেতরে টাকা আর একটি পরিচয়পত্র আছে।
আমান: এটা যার, তাকে খুঁজে বের করতেই হবে।
বন্ধু: আমান, চলো! এটা রেখে দাও। কেউ তো দেখেনি।
আমান: না বন্ধু। অন্যের জিনিস অনুমতি ছাড়া রাখা ঠিক নয়।
বর্ণনাকারী: আমান পরিচয়পত্রের ঠিকানা দেখে কাছের বাড়িতে গেল।
আমান: চাচা, এই মানিব্যাগটি কি আপনার?
বৃদ্ধ: আলহামদুলিল্লাহ! হ্যাঁ বাবা, আমি অনেক খুঁজছিলাম।
বৃদ্ধ: তুমি আমার বড় উপকার করলে। তোমাকে অনেক ধন্যবাদ।
আমান: এটা আমার দায়িত্ব ছিল, চাচা।
বর্ণনাকারী: বৃদ্ধ মানুষটি আমানের সততায় খুব খুশি হলেন।
বর্ণনাকারী: আমান বুঝল, সত্যবাদিতা ও আমানতদারি মানুষের সুন্দর গুণ।
শেষের শিক্ষা: সততা মানুষের মর্যাদা বাড়ায়। অন্যের আমানত সবসময় ফিরিয়ে দাও।`;

const scenes: IslamicScene[] = [
  { id: 1, title: 'সকালের যাত্রা', duration: 8, visual: 'Cinematic 2D animation, peaceful Bangladeshi village lane at golden sunrise, little Muslim boy Aman in modest sky-blue panjabi and small school bag walking to school, birds and trees moving gently, slow camera tracking, consistent character design, no text', caption: 'এক সুন্দর সকালে ছোট্ট আমান স্কুলে যাচ্ছিল।' },
  { id: 2, title: 'রাস্তায় মানিব্যাগ', duration: 8, visual: 'Same Aman notices a brown wallet on a clean village path, stops, bends down and picks it up, expressive curious face, medium shot then close-up, soft cinematic light, 2D hand-drawn animation', caption: 'পথের পাশে সে একটি মানিব্যাগ দেখতে পেল।' },
  { id: 3, title: 'সততার পরীক্ষা', duration: 10, visual: 'Aman opens wallet carefully and sees money and an identity card, his friend gestures to keep it, Aman shakes head with a sincere expression, clear readable gestures, cinematic 2D animation', caption: 'অন্যের জিনিস অনুমতি ছাড়া রাখা ঠিক নয়।' },
  { id: 4, title: 'মালিকের খোঁজে', duration: 8, visual: 'Aman walks through a warm Bangladeshi village neighborhood holding the wallet safely, passing trees and modest houses, smooth side tracking camera, 2D animation', caption: 'আমান পরিচয়পত্রের ঠিকানা দেখে এগিয়ে গেল।' },
  { id: 5, title: 'ফিরিয়ে দেওয়া', duration: 10, visual: 'Aman respectfully returns wallet to a kind elderly Bangladeshi man at his home entrance, elderly man smiles with relief, warm emotional close-up, modest clothing, cinematic 2D animation', caption: 'আলহামদুলিল্লাহ! তুমি আমার মানিব্যাগ ফিরিয়ে দিয়েছ।' },
  { id: 6, title: 'সুন্দর শিক্ষা', duration: 8, visual: 'Aman walks home at golden sunset smiling peacefully, elderly man waves goodbye, glowing village sky, gentle camera pullback, elegant Islamic geometric end-card motif without religious symbols, 2D animation', caption: 'সততা মানুষের মর্যাদা বাড়ায়।' },
];

type Props = { onUseStory: (script: string, scenes: IslamicScene[]) => void };

export default function IslamicStoryMaker({ onUseStory }: Props) {
  const total = scenes.reduce((sum, scene) => sum + scene.duration, 0);
  return (
    <div className="space-y-6">
      <section className="overflow-hidden rounded-3xl border border-emerald-900/10 bg-gradient-to-br from-slate-950 via-emerald-950 to-slate-900 p-6 text-white shadow-xl md:p-8">
        <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-[.18em] text-emerald-200">
          <Sparkles size={15} /> MASUD AI VIDEO STUDIO / ISLAMIC STORY MAKER
        </div>
        <div className="mt-5 grid gap-6 lg:grid-cols-[1.3fr_.7fr] lg:items-end">
          <div>
            <p className="text-sm text-emerald-200">প্রথম পর্ব • Cinematic 2D Animation</p>
            <h2 className="mt-2 text-3xl font-black leading-tight md:text-4xl">ছোট্ট আমানের<br/>সততার পরীক্ষা</h2>
            <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-200">একটি মৌলিক বাংলা নৈতিক গল্প। গল্প, দৃশ্য পরিকল্পনা, ভয়েসওভার স্ক্রিপ্ট এবং অ্যানিমেশন নির্দেশনা এক জায়গায় সাজানো।</p>
            <div className="mt-5 flex flex-wrap gap-2">
              <span className="rounded-full border border-emerald-300/30 bg-emerald-300/10 px-3 py-1.5 text-xs">বাংলা narration</span>
              <span className="rounded-full border border-emerald-300/30 bg-emerald-300/10 px-3 py-1.5 text-xs">16:9 • 1080p</span>
              <span className="rounded-full border border-emerald-300/30 bg-emerald-300/10 px-3 py-1.5 text-xs">30 FPS target</span>
            </div>
          </div>
          <div className="rounded-2xl border border-white/10 bg-white/5 p-5 backdrop-blur">
            <div className="flex items-center gap-3"><Clapperboard className="text-emerald-300"/><div><p className="text-xs text-slate-300">Production plan</p><p className="text-2xl font-bold">{scenes.length} scenes</p></div></div>
            <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
              <div className="rounded-xl bg-black/20 p-3"><p className="text-slate-400">Duration</p><p className="mt-1 font-semibold">~{Math.ceil(total / 60)} min</p></div>
              <div className="rounded-xl bg-black/20 p-3"><p className="text-slate-400">Narrator</p><p className="mt-1 font-semibold">Bangla male</p></div>
            </div>
          </div>
        </div>
      </section>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[['Story & script','Bangla original story',BookOpen],['Voice direction','Deep Bangladeshi male',Mic2],['Animation plan','Character + camera motion',Clapperboard],['Production target','Full HD 1080p',CheckCircle2]].map(([title,sub,Icon]: any) => (
          <div key={title} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <Icon className="text-emerald-700" size={20}/><p className="mt-3 font-semibold text-slate-900">{title}</p><p className="mt-1 text-xs text-slate-500">{sub}</p>
          </div>
        ))}
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm md:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div><p className="text-sm font-semibold text-emerald-700">STORYBOARD</p><h3 className="text-xl font-bold text-slate-900">৬টি সিনেমাটিক দৃশ্য</h3></div>
          <span className="rounded-full bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-emerald-800">Character consistency: Aman / blue panjabi</span>
        </div>
        <div className="mt-5 grid gap-3">
          {scenes.map(scene => (
            <article key={scene.id} className="grid gap-3 rounded-xl border border-slate-200 bg-slate-50 p-4 md:grid-cols-[48px_1fr_auto] md:items-start">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-900 font-bold text-white">{String(scene.id).padStart(2,'0')}</div>
              <div><div className="flex flex-wrap items-center gap-2"><h4 className="font-bold text-slate-900">{scene.title}</h4><span className="text-xs text-slate-500">{scene.duration}s</span></div><p className="mt-1 text-sm text-slate-700">{scene.caption}</p><p className="mt-2 text-xs leading-5 text-slate-500">{scene.visual}</p></div>
              <span className="text-xs font-medium text-emerald-800">2D shot</span>
            </article>
          ))}
        </div>
      </section>

      <section className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm leading-6 text-amber-950">
        <strong>Production capability note:</strong> এই মডিউল গল্প ও storyboard প্রস্তুত করে। বর্তমান backend-এর render path-এ dedicated 2D character rig/lip-sync এবং premium Bangla male TTS এখনো সংযুক্ত নয়। সেগুলো সক্রিয় না থাকলে সিস্টেম সেগুলো সম্পন্ন হয়েছে বলে দেখাবে না।
      </section>

      <div className="flex flex-col gap-3 rounded-2xl border border-emerald-900/10 bg-white p-5 shadow-sm sm:flex-row sm:items-center sm:justify-between">
        <div><h3 className="font-bold text-slate-900">এই গল্প দিয়ে প্রজেক্ট শুরু করো</h3><p className="mt-1 text-sm text-slate-500">স্ক্রিপ্ট ও scene prompts Create Video workspace-এ পাঠাবে।</p></div>
        <button onClick={() => onUseStory(storyScript, scenes)} className="inline-flex items-center justify-center gap-2 rounded-xl bg-emerald-800 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-emerald-900/15 transition hover:bg-emerald-700">
          <WandSparkles size={17}/> Use this story
        </button>
      </div>
    </div>
  );
}
