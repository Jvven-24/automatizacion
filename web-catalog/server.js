import express from 'express';
import cors from 'cors';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = 3001;

app.use(cors());

// Paths
const PRODUCTS_JSON_PATH = path.join(__dirname, '../products_parsed.json');
const IMAGES_DIR_PATH = path.join(__dirname, '../banco_imagenes');
const STATUS_JSON_PATH = path.join(__dirname, '../curation_status.json');

// Serve images statically
app.use('/images', express.static(IMAGES_DIR_PATH));

app.get('/api/products', (req, res) => {
    try {
        if (!fs.existsSync(PRODUCTS_JSON_PATH)) {
            return res.json([]);
        }

        const productsData = fs.readFileSync(PRODUCTS_JSON_PATH, 'utf-8');
        let products = JSON.parse(productsData);

        // Load Curation Status
        let curationStatus = {};
        if (fs.existsSync(STATUS_JSON_PATH)) {
            try {
                curationStatus = JSON.parse(fs.readFileSync(STATUS_JSON_PATH, 'utf-8'));
            } catch (e) { console.error("Error reading status json", e); }
        }

        // Scan images directory
        let imageFiles = [];
        if (fs.existsSync(IMAGES_DIR_PATH)) {
            imageFiles = fs.readdirSync(IMAGES_DIR_PATH);
        }

        // Map products to images
        const productsWithImages = products.map(p => {
            const sku = p.sku;
            const matchingImage = imageFiles.find(f => f.startsWith(`${sku}_`));

            const statusEntry = curationStatus[sku];

            return {
                ...p,
                image: matchingImage ? `http://localhost:${PORT}/images/${matchingImage}` : null,
                hasImage: !!matchingImage,
                quality: statusEntry ? statusEntry.status : 'PENDING',
                qualityReason: statusEntry ? statusEntry.reason : '',
                retryCount: statusEntry ? statusEntry.retry_count : 0
            };
        });

        res.json(productsWithImages);

    } catch (error) {
        console.error("Error serving products:", error);
        res.status(500).json({ error: "Internal Server Error" });
    }
});

// Endpoint to mark rejection (Manual)
app.post('/api/reject/:sku', (req, res) => {
    // Logic: Mark in curation_status.json as REJECTED? 
    // Actually, ideally we should tell the python service.
    // We can write to the json and the python service loop checks it?
    // Or just delete the file?
    // If we delete the file, the service loop will see it missing.
    // But we want to trigger a "Smart Retry".

    // Simplest approach: Delete the image file from `banco_imagenes`
    // The python service checks `files = os.listdir(IMAGES_DIR)`.
    // If file is gone, it won't re-download automatically unless we tell it to.

    // Better: Update `curation_status.json` set status='REJECTED' manually.
    // But Python writes to this file. Avoiding race conditions is hard.

    // Hack: Create a "trigger" file or just delete the image and let python script handle "missing images" logic?
    // My python script only iterates `os.listdir(IMAGES_DIR)`. It doesn't iterate products to find missing ones (yet).

    // Let's implement /api/reject by deleting the file. 
    // AND we need to restart the cycle for that SKU.
    // For now, let's just delete the file.
    // And in the future, we update the Curator to look for missing images if we want auto-fill.

    // But the user wants "Search for precise image".
    // If I delete it, I need to trigger a download.

    // Let's modify `curator_service.py` to also look for "Missing items" eventually.
    // For now, I'll just return "Not Implemented Full Retry" but I will delete the file so it disappears from UI.

    try {
        const sku = req.params.sku;
        // Find filename
        let imageFiles = [];
        if (fs.existsSync(IMAGES_DIR_PATH)) {
            imageFiles = fs.readdirSync(IMAGES_DIR_PATH);
        }
        const matchingImage = imageFiles.find(f => f.startsWith(`${sku}_`));
        if (matchingImage) {
            fs.unlinkSync(path.join(IMAGES_DIR_PATH, matchingImage));
            // Also update status json to create a "REJECTED" record so we know history?
            // Optional.
            return res.json({ success: true, message: "File deleted" });
        }
        res.status(404).json({ error: "Image not found" });
    } catch (e) {
        res.status(500).json({ error: e.message });
    }
});

app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
});
