# রেমেডি সার্চ — PWA

## ১. ডেটা তৈরি (PC-তে, একবার)
```
python make_data.py "FIND_YOUR_REMEDY.pdf"
```
এটি `data.js` তৈরি করবে। (Windows-এ `python`, macOS/Linux-এ `python3`)

## ২. অনলাইনে হোস্ট করা (ফ্রি, GitHub Pages)
1. GitHub-এ একটি নতুন **পাবলিক/প্রাইভেট** repository বানান।
   প্রাইভেট রাখলে শুধু আপনি দেখতে পাবেন, তবে GitHub Pages-এর জন্য paid প্ল্যান লাগতে পারে।
2. এই ফোল্ডারের ফাইলগুলো repository-তে আপলোড করুন (`remedy_search.py`, `make_data.py`, `make_icons.py` সহ সব ফাইল)।
3. **Settings → Pages → Branch: main, folder: / (root)** → Save।
4. কয়েক মিনিট পর `https://<আপনার-নাম>.github.io/<repo-নাম>/` ঠিকানা পাবেন।

PWA-র জন্য HTTPS লাগে, তাই এই ঠিকানাটিই ব্যবহার করুন।

**বইয়ের PDF ও `data.js` আপলোড করবেন না।** `data.js`-এ বইয়ের তথ্য আছে। যদি আপনি সেটি পাবলিক repository-তে রাখেন, তা সবাই দেখতে পাবে। ফাইলটি আপলোডের আগে `.gitignore`-এ `data.js` যোগ করুন, অথবা প্রাইভেট repository ব্যবহার করুন।

## ৩. ফোনে ইনস্টল
- **Android (Chrome):** ঠিকানা খুলুন → মেনু (⋮) → **Add to Home screen** / **Install app**।
- **iPhone (Safari):** Share (↑) → **Add to Home Screen**।

একবার খোলার পর অফলাইনেও কাজ করবে।

## ৪. ডেটা বদলালে
`data.js` নতুন করে তৈরি করে আপলোড করুন। অ্যাপ নেটওয়ার্ক থেকে নতুন ফাইল নেবে, তাই পুরোনো ক্যাশ নিয়ে সমস্যা হবে না।
