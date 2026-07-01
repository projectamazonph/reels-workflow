# Content Calendar & Upload Guide — Project Amazon PH

## Upload Priority Order

### Phase 1: Latest Content First (Weeks 1-3)
Upload in this order for maximum freshness signal:

#### Week 1 — Wave 18 (7 videos)
| Day | Video ID | Title | SEO Title |
|-----|----------|-------|-----------|
| Mon | P__A2Vpz0mo | Wave 18 - Session 1 | Amazon PPC Wave 18 Session 1 - PPC Masterclass |
| Tue | 1oPkcgZL3rw | Wave 18 - Session 2 | Amazon PPC Wave 18 Session 2 - PPC Masterclass |
| Wed | auJCZ3G3has | Wave 18 - Session 3 | Amazon PPC Wave 18 Session 3 - PPC Masterclass |
| Thu | MknMh68tFus | Wave 18 - Session 4 | Amazon PPC Wave 18 Session 4 - PPC Masterclass |
| Fri | c24PTBckT0M | Wave 18 - Session 5 | Amazon PPC Wave 18 Session 5 - PPC Masterclass |
| Sat | ERjH18jc1EI | Wave 18 - Session 6 | Amazon PPC Wave 18 Session 6 - PPC Masterclass |
| Sun | DvEEIrH1UVw | Wave 18 - Session 7 | Amazon PPC Wave 18 Session 7 - PPC Masterclass |

#### Week 2 — Wave 17 + Sponsored Ads (11 videos)
| Day | Video ID | Title |
|-----|----------|-------|
| Mon | CPEDLTrhI1c | Wave 17 - Session 1 |
| Tue | 3MjD-OjnIk4 | Wave 17 - Session 2 |
| Wed | Qm_fvgTvfbk | Wave 17 - Session 3 |
| Thu | IiKHdlt3dQg | Wave 17 - Session 4 |
| Fri | 2uJ0KA8Axp0 | Wave 17 - Session 5 |
| Sat | EwnVwwWsICY | Wave 17 - Session 6 |
| Sun | yfv-CcCt9ww | Wave 17 - Session 7 |

#### Week 3 — Wave 17 (cont) + Sponsored Ads (9 videos)
| Day | Video ID | Title |
|-----|----------|-------|
| Mon | OA-YsLxZoCI | Wave 17 - Session 8 |
| Tue | Zm1v3XgJ3as | Sponsored Display |
| Wed | IDmtJzYGwpI | Sponsored Brands |
| Thu | POPCW-MHuiQ | Sponsored Products Manual KW |
| Fri | vUn3eYcR-FE | Campaign Optimization |
| Sat | 9DZ7uBaSXSw | PPC Bulk File Operations |
| Sun | fpg4vUA275g | Teikametrics Session |

### Phase 2: Wave 16 + PPC Strategy (Weeks 4-5)
Continue working backward through waves...

### Phase 3: Elite Program (Week 6)
Upload Elite PPC sessions first, then Elite tiers I-VI.

### Phase 4: Coaching & General (Week 7)
1-on-1 sessions and remaining content.

---

## Per-Video Upload Checklist

For each video, complete these steps:

### 1. Pre-Upload
- [ ] Read `seo-metadata.json` for this video ID
- [ ] Prepare thumbnail (1280x720)
- [ ] Prepare custom thumbnail text

### 2. Upload to YouTube Studio
- [ ] Upload video file
- [ ] Set **Title** from `seo_title` field
- [ ] Paste **Description** from `seo_description` field
- [ ] Add **Tags** from `tags` array
- [ ] Set **Category** to "Education"
- [ ] Set **Language** to "English"
- [ ] Add to correct **Playlist**

### 3. Thumbnail
- [ ] Upload custom thumbnail
- [ ] Verify text is readable on mobile
- [ ] Check contrast and branding

### 4. End Screen & Cards
- [ ] Add end screen (subscribe + next video)
- [ ] Add 2-3 info cards to related videos
- [ ] Link to playlist in description

### 5. Settings
- [ ] Set visibility to Public (or Scheduled)
- [ ] Enable comments
- [ ] Allow embedding
- [ ] Set upload to appropriate date/time

### 6. Post-Upload
- [ ] Verify video plays correctly
- [ ] Check description links work
- [ ] Verify tags are saved
- [ ] Share to community tab
- [ ] Cross-post to social media

---

## Batch Upload via YouTube Studio

### Option A: Manual (Recommended for Quality)
Follow the checklist above for each video. Takes ~5 min per video.

### Option B: Bulk Upload via YouTube Data API
If you have YouTube Data API access:
```bash
# Upload video with metadata
python scripts/upload_youtube.py --video-id VIDEO_ID --metadata output/seo-metadata.json
```

### Option C: CSV Import
Use the `seo-metadata.csv` file:
1. Open in Google Sheets
2. Review all titles, descriptions, tags
3. Manual upload with reference sheet open

---

## Thumbnail Templates

### Wave Training Template
```
Background: Blue gradient (#1a1a2e → #16213e)
Text: "WAVE {X}" in large yellow (#f5c518)
Subtitle: "Session {Y}" in white
Corner: PAPH logo
```

### Elite Template
```
Background: Black (#0a0a0a) with gold (#d4af37) accent
Text: "ELITE {tier}" in gold
Icon: Crown or star
Corner: PAPH logo
```

### PPC Strategy Template
```
Background: Dark green (#0d3b0d)
Text: Topic in white, bold
Highlight: Key metric in yellow
Arrow: Showing improvement trend
```

---

## SEO Monitoring Dashboard

### Weekly Metrics to Track
| Metric | Target | Tool |
|--------|--------|------|
| Watch Time | >40% avg | YouTube Studio |
| CTR | >5% | YouTube Studio |
| Search Impressions | ↑ weekly | YouTube Studio |
| Subscriber Growth | +50/week | YouTube Studio |
| Top Traffic Source | Search > Suggested | YouTube Studio |

### Monthly Actions
1. Update underperforming thumbnails
2. Refresh descriptions with new links
3. Add cards to old videos linking to new ones
4. Review and respond to comments
5. Create community posts for engagement

---

## Hashtag Strategy

### Primary Hashtags (use on every video)
```
#AmazonPPC #PPCTraining #AmazonAdvertising
```

### Category Hashtags
| Category | Hashtags |
|----------|----------|
| Wave Training | #AmazonPPC #WaveTraining #PPCFundamentals |
| Elite | #ElitePPC #AdvancedAmazon #SellerElite |
| PPC Strategy | #PPCTips #CampaignOptimization #ACoS |
| Sponsored | #SponsoredProducts #SponsoredBrands #AmazonAds |
| Coaching | #PPCCoaching #AccountReview #RealResults |

### Trending Hashtags (check monthly)
- #AmazonSeller2026
- #PPCTutorial
- #AmazonFBA
- #EcommercePPC

---

*Generated for Project Amazon PH — June 2026*
