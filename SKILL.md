---
name: chaijie-video-shot-language-template
description: Analyze short videos under 20 seconds from an uploaded file or public video URL, focusing only on visual shot language for Seedance, Grok, and similar AI video tools. Use when the user wants to 拆解, replicate, reverse-engineer, or convert a short video into copy-ready TXT prompts describing framing, shot size, camera angle, camera movement, composition, subject action, lighting, color, pacing, and transitions. Do not analyze background music, voiceover, dialogue, captions, or sound design.
---

# Chaijie Video Shot Language Template

## Purpose

拆解 20 秒以内短视频的纯视觉镜头语言，并输出可直接复制到 Seedance、Grok 或类似 AI 视频工具的 TXT 提示词。只关注画面，不分析背景音、画外音、台词、歌词、音效或配乐。

When the user wants to recreate the video with their own product, generate the actual 9 storyboard keyframe images before the final image-to-video prompt. Do not stop at storyboard-image prompts unless the user explicitly asks for prompts only.

## Workflow

1. Accept a local video file or public video URL.
2. Use `scripts/extract_video_frames.py` when a video file or URL is available.
3. Reject videos longer than 20 seconds unless the user asks to analyze a specific segment within the first 20 seconds.
4. Inspect the extracted frames and metadata.
5. Break the video into visible shots by scene, framing, action, or camera-movement changes.
6. If the user provides product/person/reference images or asks for 分镜图, generate the actual storyboard keyframe images before the final video prompt.
7. Output plain TXT in Chinese unless the user asks for another language.

## Extraction

Requires `ffmpeg` and `ffprobe` on PATH for video files or URLs. If either tool is missing, tell the user to install ffmpeg first or provide already-extracted frames from the video.

Run:

```bash
python3 scripts/extract_video_frames.py INPUT --output work/video-shot-analysis
```

The script creates:

```text
work/video-shot-analysis/
├── metadata.json
└── frames/
    ├── frame_0000.jpg
    ├── frame_0001.jpg
    └── ...
```

Use `--interval 0.5` for faster visual rhythm or dense shot changes:

```bash
python3 scripts/extract_video_frames.py INPUT --output work/video-shot-analysis --interval 0.5
```

## Visual Analysis Rules

- Only analyze visual shot language.
- Ignore background music, voiceover, dialogue, lyrics, sound effects, and audio mood.
- If subtitles or on-screen text appear, mention them only as visual layout elements, not as copywriting content.
- Do not include audio instructions in Seedance or Grok prompts.
- Describe uncertain details as inferred.
- Prefer concrete camera and composition language over vague style labels.
- Preserve the original shot order, timing, visual rhythm, and transition logic.
- Convert replaceable subject/product/person details into variables when useful.

## Product Reference Intake

When the user wants to replace the original subject with their own product, ask for or use any available product references before generating storyboard images:

- 产品主图: clear front view, preferably clean background.
- 细节图: fabric, pattern, logo, texture, color, silhouette, structure, packaging, or key selling feature.
- 背面/侧面图: required when the video shows multiple angles.
- 上身/使用场景图: especially important for clothing, shoes, bags, jewelry, accessories, or handheld products.
- 人物/模特参考: use only as a visual consistency reference when the user provides it.

If the user has not provided product references, still output a reusable visual template, but state that actual product-accurate storyboard images should be generated after product images are supplied. Do not invent exact product details that are not visible or provided.

## Storyboard Image Workflow

Use this workflow whenever the user asks for 分镜图, storyboard images, keyframes, 9宫格, or wants a complete image-to-video workflow:

1. Extract or inspect the video as usual.
2. Convert the visual rhythm into exactly 9 storyboard beats.
3. For each beat, derive one static keyframe image generation instruction internally that preserves:
   - original framing, shot size, angle, composition, lighting, color, scene, and pose/action moment;
   - the user's product/person reference details;
   - consistent product shape, garment pattern, color, texture, and logo placement.
4. Generate actual storyboard images, preferably:
   - one 3x3 storyboard grid for quick preview, or
   - 9 separate keyframe images for upload to Seedance/Grok.
5. Save the generated images as user-facing deliverables when working in a filesystem-backed environment.
6. After storyboard images are prepared, output the final image-to-video TXT prompt that references `@*1至9` and the product reference tag `@**`.

Important:

- Storyboard images are static keyframes for the video model, not exact copied frames from the source video.
- Keep the source video's camera language and rhythm, but replace the subject/product only where the user asks.
- For clothing, preserve clothing pattern, garment structure, sleeve/pant length, fit, fabric, and color across all 9 images.
- For non-clothing products, replace "衣服图案款式" with the correct consistency target, such as 产品外观结构, 包装版式, 材质纹理, logo位置, or 颜色比例.
- If using image generation tools, treat product images as reference images. Do not claim pixel-perfect identity; say "尽量保持一致" unless the downstream tool supports strict reference locking.
- Do not make storyboard-image prompts the primary deliverable when the user asked for images. Use prompts only as internal generation instructions or optional appendix.

## Shot-Language Vocabulary

Use these categories consistently:

- 景别: 远景, 全景, 中景, 中近景, 近景, 特写, 大特写
- 机位: 平视, 俯拍, 仰拍, 侧拍, 斜侧拍, 顶拍, 主观视角
- 构图: 居中, 三分法, 对称, 前景遮挡, 留白, 对角线, 框架式构图
- 运镜: 固定机位, 推镜, 拉镜, 横移, 跟拍, 环绕, 摇镜, 轻微手持晃动, 快速切换
- 动作: 入画, 出画, 展示, 旋转, 拿起, 放下, 靠近镜头, 指向主体, 使用产品
- 光线: 自然光, 柔光, 硬光, 逆光, 侧光, 顶光, 暗调, 高亮
- 色彩: 冷色, 暖色, 高饱和, 低饱和, 清透, 复古, 高对比, 柔和
- 转场: 硬切, 遮挡转场, 动作衔接, 推近转场, 拉远转场, 匹配剪辑

## Output Format

When the user only needs the final video prompt, output this TXT structure:

```text
基于分镜图@*1至9的顺序生成连贯视频。产品形态参考@**
保证与衣服图案款式100%一致、

| 分镜 | 阶段 | 景别 | 运镜 | 主体动态 | 画面内容 | 情绪氛围 |
|---|---|---|---|---|---|---|
| 分镜1 | Hook | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
| 分镜2 | Hook | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
| 分镜3 | Hook | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
| 分镜4 | Solution | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
| 分镜5 | Solution | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
| 分镜6 | Solution | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
| 分镜7 | Trust & CTA | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
| 分镜8 | Trust & CTA | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
| 分镜9 | Trust & CTA | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
```

Formatting rules:

- Always output exactly 9 storyboard rows.
- If the source video has fewer than 9 visible shots, split the visual rhythm into 9 logical storyboard beats.
- If the source video has more than 9 visible shots, merge them into 9 usable storyboard beats.
- Keep the stage labels exactly as: 分镜1-3 `Hook`, 分镜4-6 `Solution`, 分镜7-9 `Trust & CTA`.
- Fill every cell with concrete visual shot-language details. Do not leave placeholders.
- Keep the first two prompt lines exactly unless the user provides different reference tags.
- For non-clothing products, adapt "衣服图案款式" to the relevant product consistency requirement only when necessary.

When storyboard images are part of the request, generate the actual images first, then output these sections in order:

```text
一、分镜图成品

已生成:
- 3x3分镜九宫格: （文件路径或图片预览）
- 分镜图1-9: （文件路径或图片预览，按顺序列出）

二、图生视频提示词

基于分镜图@*1至9的顺序生成连贯视频。产品形态参考@**
保证与衣服图案款式100%一致、

| 分镜 | 阶段 | 景别 | 运镜 | 主体动态 | 画面内容 | 情绪氛围 |
|---|---|---|---|---|---|---|
| 分镜1 | Hook | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
...
| 分镜9 | Trust & CTA | （景别） | （运镜方式） | （人物/产品动作状态） | （画面描述） | （情绪描述） |
```

Storyboard-image generation rules:

- Always generate exactly 9 storyboard keyframe images when this workflow is requested, unless the user explicitly asks for a single 3x3 grid only.
- Each generated image is one still frame, not a moving shot.
- Keep the 9 images visually continuous: same product, same person if applicable, same overall style unless the source video changes styling.
- Do not include audio, dialogue, voiceover, music, or sound-effect instructions.
- If the user asks for prompts only, output the 9 storyboard-image prompts instead of generating images.
- If image generation is unavailable, explain the limitation and provide the 9 generation instructions as a fallback.

## Quality Bar

The final text should let the user recreate the same visual template with a different subject or product. If the extracted frames are too blurry, too few, or visually ambiguous, state the limitation and still provide the best visual template reconstruction possible.

When storyboard images are requested, the deliverable should complete the full workflow: product reference images -> generated 9 storyboard keyframes -> image-to-video prompt.
