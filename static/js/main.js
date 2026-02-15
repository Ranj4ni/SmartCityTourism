// Initialize map
let map = L.map('map').setView([20, 0], 2); // Start with a world view
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>'
}).addTo(map);

let markers = [];

document.getElementById('searchBtn').addEventListener('click', function () {
    const country = document.getElementById('countryInput').value;
    const state = document.getElementById('stateInput').value;
    const district = document.getElementById('districtInput').value;
    const category = document.getElementById('categorySelect').value;

    const resultsSection = document.getElementById('resultsSection');
    const loading = document.getElementById('loading');
    const errorAlert = document.getElementById('errorAlert');
    const fallbackAlert = document.getElementById('fallbackAlert');
    const placesList = document.getElementById('placesList');
    const resultCount = document.getElementById('resultCount');

    // Reset UI
    errorAlert.style.display = 'none';
    fallbackAlert.style.display = 'none';
    placesList.innerHTML = '';

    if (!country || !district || !category) {
        errorAlert.textContent = 'Please enter Country, District/City, and select a Category.';
        errorAlert.style.display = 'block';
        return;
    }

    loading.style.display = 'block';
    resultsSection.style.display = 'none';

    // Clear existing markers
    markers.forEach(marker => map.removeLayer(marker));
    markers = [];

    // Construct Query Params
    const queryParams = new URLSearchParams({
        country: country,
        state: state,
        district: district,
        category: category
    });

    fetch(`/api/places?${queryParams.toString()}`)
        .then(response => {
            if (!response.ok) {
                return response.json().then(err => { throw new Error(err.error || 'Network response was not ok'); });
            }
            return response.json();
        })
        .then(data => {
            loading.style.display = 'none';
            resultsSection.style.display = 'flex';

            if (data.fallback) {
                fallbackAlert.style.display = 'block';
            }

            if (data.city) {
                map.setView([data.city.lat, data.city.lon], 13);
            }

            resultCount.textContent = data.places.length;

            if (data.places.length === 0) {
                const emptyMsg = document.createElement('div');
                emptyMsg.className = 'text-center p-4 text-muted border rounded bg-light';
                emptyMsg.innerHTML = '<i class="bi bi-geo-alt display-4 d-block mb-3"></i>No places found for this category.';
                placesList.appendChild(emptyMsg);
            } else {
                data.places.forEach(place => {
                    // Add to list
                    const listItem = document.createElement('a');
                    listItem.className = 'list-group-item list-group-item-action p-3 mb-2 border rounded shadow-sm';
                    listItem.href = "#";

                    // Star Rating logic
                    const rating = place.rating || 0;
                    const stars = '⭐'.repeat(Math.round(rating)) + '<span class="text-muted" style="filter: grayscale(1);">' + '⭐'.repeat(5 - Math.round(rating)) + '</span>';

                    listItem.innerHTML = `
                        <div class="d-flex w-100 justify-content-between align-items-start mb-1">
                            <div>
                                <h6 class="mb-0 fw-bold text-dark text-truncate" style="max-width: 200px;">${place.name}</h6>
                                <div class="text-warning small mb-1">
                                    ${stars} <span class="text-muted">(${rating})</span>
                                </div>
                            </div>
                            <small class="badge bg-light text-primary border border-primary rounded-pill">${place.category}</small>
                        </div>
                        <p class="mb-2 text-muted small text-truncate"><i class="bi bi-geo-alt-fill text-danger me-1"></i> ${place.address}</p>
                        
                        <div class="d-flex justify-content-between align-items-center mt-2">
                             <div>
                                <button class="btn btn-sm btn-outline-primary py-0 px-2 review-btn me-2" data-place-id="${place.id}" data-place-name="${place.name}" data-rating="${rating}">
                                    <i class="bi bi-star me-1"></i> Reviews (${place.review_count})
                                </button>
                                <a href="https://www.google.com/maps/dir/?api=1&destination=${place.lat},${place.lon}" target="_blank" class="btn btn-sm btn-direction py-0 px-2 direction-btn">
                                    <i class="bi bi-cursor-fill me-1"></i> Route
                                </a>
                             </div>
                             ${place.is_mock ? '<small class="text-warning"><i class="bi bi-info-circle me-1"></i>Demo</small>' : ''}
                        </div>
                    `;

                    // Click handlers
                    listItem.addEventListener('click', (e) => {
                        if (e.target.closest('.review-btn') || e.target.closest('.direction-btn')) return;
                        e.preventDefault();
                        if (place.lat && place.lon) {
                            map.setView([place.lat, place.lon], 16, { animate: true, duration: 1.5 });
                            const targetMarker = markers.find(m => m.getLatLng().lat == place.lat && m.getLatLng().lng == place.lon);
                            if (targetMarker) {
                                targetMarker.openPopup();
                            }
                        }
                    });

                    // Add marker to map
                    if (place.lat && place.lon) {
                        const marker = L.marker([place.lat, place.lon]).addTo(map);
                        marker.bindPopup(`
                            <div class="text-center">
                                <h6 class="mb-1 fw-bold">${place.name}</h6>
                                <span class="badge bg-primary mb-2">${place.category}</span>
                                <p class="mb-2 small text-muted">${place.address}</p>
                                <a href="https://www.google.com/maps/dir/?api=1&destination=${place.lat},${place.lon}" target="_blank" class="btn btn-sm btn-success w-100">
                                    <i class="bi bi-cursor-fill me-1"></i> Get Directions
                                </a>
                            </div>
                        `);
                        markers.push(marker);
                    }

                    // Review Button
                    const reviewBtn = listItem.querySelector('.review-btn');
                    reviewBtn.addEventListener('click', (e) => {
                        e.preventDefault(); e.stopPropagation();
                        openReviewsModal(place);
                    });

                    placesList.appendChild(listItem);
                });
            }
        })
        .catch(error => {
            loading.style.display = 'none';
            errorAlert.textContent = `Error: ${error.message}`;
            errorAlert.style.display = 'block';
        });
});

// Reviews Modal Logic
const reviewsModal = new bootstrap.Modal(document.getElementById('reviewsModal'));
const reviewForm = document.getElementById('reviewForm');

function openReviewsModal(place) {
    document.getElementById('modalPlaceName').textContent = place.name;
    document.getElementById('modalRatingValue').textContent = place.rating || 0;

    // Set stars in modal header
    const rating = Math.round(place.rating || 0);
    document.getElementById('modalRatingStars').innerHTML = '⭐'.repeat(rating) + '<span class="text-secondary" style="opacity:0.3;">' + '⭐'.repeat(5 - rating) + '</span>';

    document.getElementById('reviewPlaceId').value = place.id;

    fetchReviews(place.id);
    reviewsModal.show();
}

function fetchReviews(placeId) {
    const list = document.getElementById('modalReviewsList');
    list.innerHTML = '<div class="text-center p-3"><div class="spinner-border text-primary spinner-border-sm"></div></div>';

    fetch(`/api/reviews?place_id=${encodeURIComponent(placeId)}`)
        .then(res => res.json())
        .then(reviews => {
            list.innerHTML = '';
            document.getElementById('reviewCount').textContent = reviews.length;

            if (reviews.length === 0) {
                list.innerHTML = '<div class="text-center text-muted p-3">No reviews yet. Be the first!</div>';
                return;
            }

            reviews.forEach(review => {
                const item = document.createElement('div');
                item.className = 'review-item';
                const date = new Date(review.timestamp).toLocaleDateString();
                const stars = '⭐'.repeat(review.rating);

                item.innerHTML = `
                    <div class="d-flex align-items-start">
                        <div class="review-avatar me-3">${review.user_name.charAt(0).toUpperCase()}</div>
                        <div class="flex-grow-1">
                            <div class="d-flex justify-content-between">
                                <h6 class="mb-0 fw-bold">${review.user_name}</h6>
                                <small class="text-muted">${date}</small>
                            </div>
                            <div class="text-warning small mb-1">${stars}</div>
                            <p class="mb-0 text-dark">${review.review_text}</p>
                        </div>
                    </div>
                `;
                list.appendChild(item);
            });
        })
        .catch(err => {
            list.innerHTML = '<div class="text-danger p-3">Failed to load reviews.</div>';
        });
}

reviewForm.addEventListener('submit', function (e) {
    e.preventDefault();

    const placeId = document.getElementById('reviewPlaceId').value;
    const name = document.getElementById('reviewName').value;
    const rating = document.getElementById('reviewRating').value;
    const text = document.getElementById('reviewText').value;
    const submitBtn = reviewForm.querySelector('button[type="submit"]');

    const originalBtnText = submitBtn.textContent;
    submitBtn.textContent = 'Posting...';
    submitBtn.disabled = true;

    fetch('/api/reviews', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            place_id: placeId,
            user_name: name || 'Anonymous',
            rating: rating,
            review_text: text
        })
    })
        .then(res => {
            if (!res.ok) throw new Error('Failed to post review');
            return res.json();
        })
        .then(data => {
            // Reset form
            reviewForm.reset();
            // Refresh reviews
            fetchReviews(placeId);
            // Hint: In a real app we might update the main list rating too, but skipping for simplicity now
        })
        .catch(err => {
            alert(err.message);
        })
        .finally(() => {
            submitBtn.textContent = originalBtnText;
            submitBtn.disabled = false;
        });
});
