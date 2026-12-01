<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && backlogItem" class="modal-overlay" @click="close">
        <div class="modal-container" @click.stop>
          <div class="modal-header">
            <h3 class="modal-title">{{ mode === 'view' ? 'Purchase Order' : 'Create Purchase Order' }}</h3>
            <button class="close-button" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <div class="item-summary">
              <h4 class="item-name">{{ backlogItem.item_name }}</h4>
              <div class="summary-grid">
                <div class="info-item">
                  <div class="info-label">SKU</div>
                  <div class="info-value mono">{{ backlogItem.item_sku }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">Order ID</div>
                  <div class="info-value mono">{{ backlogItem.order_id }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">Shortage</div>
                  <div class="info-value shortage">{{ shortage }} units</div>
                </div>
              </div>
            </div>

            <!-- Create mode -->
            <form v-if="mode === 'create'" id="po-form" class="po-form" @submit.prevent="submit">
              <div class="form-field">
                <label for="po-supplier">Supplier</label>
                <input id="po-supplier" v-model="form.supplier_name" type="text" required :disabled="submitting" />
              </div>
              <div class="form-row">
                <div class="form-field">
                  <label for="po-quantity">Quantity</label>
                  <input id="po-quantity" v-model.number="form.quantity" type="number" min="1" step="1" required :disabled="submitting" />
                </div>
                <div class="form-field">
                  <label for="po-cost">Unit Cost (USD)</label>
                  <input id="po-cost" v-model.number="form.unit_cost" type="number" min="0" step="0.01" required :disabled="submitting" />
                </div>
              </div>
              <div class="form-field">
                <label for="po-date">Expected Delivery Date</label>
                <input id="po-date" v-model="form.expected_delivery_date" type="date" required :disabled="submitting" />
              </div>
              <div class="form-field">
                <label for="po-notes">Notes (optional)</label>
                <textarea id="po-notes" v-model="form.notes" rows="3" :disabled="submitting"></textarea>
              </div>
              <div v-if="error" class="error-message" role="alert">{{ error }}</div>
            </form>

            <!-- View mode -->
            <div v-else>
              <div v-if="loading" class="state-message">Loading purchase order...</div>
              <div v-else-if="error" class="error-message" role="alert">{{ error }}</div>
              <div v-else-if="po" class="info-grid">
                <div class="info-item">
                  <div class="info-label">PO ID</div>
                  <div class="info-value mono">{{ po.id }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">Status</div>
                  <div class="info-value"><span class="badge" :class="statusClass">{{ po.status }}</span></div>
                </div>
                <div class="info-item">
                  <div class="info-label">Supplier</div>
                  <div class="info-value">{{ po.supplier_name }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">Quantity</div>
                  <div class="info-value">{{ po.quantity }} units</div>
                </div>
                <div class="info-item">
                  <div class="info-label">Unit Cost</div>
                  <div class="info-value">{{ formatCurrencyWithDecimals(po.unit_cost, 'USD', 2) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">Total</div>
                  <div class="info-value">{{ formatCurrencyWithDecimals(po.quantity * po.unit_cost, 'USD', 2) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">Expected Delivery</div>
                  <div class="info-value">{{ formatDate(po.expected_delivery_date) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">Created</div>
                  <div class="info-value">{{ formatDate(po.created_date) }}</div>
                </div>
                <div class="info-item full-width">
                  <div class="info-label">Notes</div>
                  <div class="info-value">{{ po.notes || 'None' }}</div>
                </div>
              </div>
            </div>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn-secondary" @click="close">
              {{ mode === 'view' ? 'Close' : 'Cancel' }}
            </button>
            <button
              v-if="mode === 'create'"
              type="submit"
              form="po-form"
              class="btn-primary"
              :disabled="!isValid || submitting"
            >
              {{ submitting ? 'Creating...' : 'Create Purchase Order' }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { api } from '../api'
import { formatCurrencyWithDecimals } from '../utils/currency'

const props = defineProps({
  isOpen: { type: Boolean, default: false },
  backlogItem: { type: Object, default: null },
  mode: { type: String, default: 'create' }
})

const emit = defineEmits(['close', 'po-created'])

const form = ref({})
const po = ref(null)
const loading = ref(false)
const submitting = ref(false)
const error = ref(null)

const shortage = computed(() => {
  if (!props.backlogItem) return 0
  return props.backlogItem.quantity_needed - props.backlogItem.quantity_available
})

const isValid = computed(() => {
  const f = form.value
  return (
    f.supplier_name?.trim() &&
    Number.isFinite(f.quantity) && f.quantity > 0 &&
    Number.isFinite(f.unit_cost) && f.unit_cost >= 0 &&
    !!f.expected_delivery_date
  )
})

const statusClass = computed(() => {
  const s = (po.value?.status || '').toLowerCase()
  if (['received', 'delivered', 'completed'].includes(s)) return 'success'
  if (['cancelled', 'canceled'].includes(s)) return 'danger'
  if (s === 'pending') return 'warning'
  return 'info'
})

const resetForm = () => {
  form.value = {
    supplier_name: '',
    quantity: shortage.value > 0 ? shortage.value : 1,
    unit_cost: null,
    expected_delivery_date: '',
    notes: ''
  }
}

// Pull the backend's `detail` message when available (400/404/409), else fall back.
const errorMessage = (err, fallback) => {
  const detail = err?.response?.data?.detail
  return typeof detail === 'string' ? detail : fallback
}

const loadPO = async () => {
  loading.value = true
  try {
    po.value = await api.getPurchaseOrderByBacklogItem(props.backlogItem.id)
  } catch (err) {
    console.error('Failed to load purchase order:', err)
    error.value = err?.response?.status === 404
      ? 'No purchase order found for this item.'
      : errorMessage(err, 'Failed to load purchase order.')
  } finally {
    loading.value = false
  }
}

// Reset all transient state each time the modal opens (or the target item changes while open)
watch(
  () => [props.isOpen, props.backlogItem?.id, props.mode],
  () => {
    if (!props.isOpen || !props.backlogItem) return
    error.value = null
    po.value = null
    submitting.value = false
    if (props.mode === 'view') {
      loadPO()
    } else {
      resetForm()
    }
  },
  { immediate: true }
)

const submit = async () => {
  if (!isValid.value || submitting.value) return
  submitting.value = true
  error.value = null
  try {
    const created = await api.createPurchaseOrder({
      backlog_item_id: props.backlogItem.id,
      supplier_name: form.value.supplier_name.trim(),
      quantity: form.value.quantity,
      unit_cost: form.value.unit_cost,
      expected_delivery_date: form.value.expected_delivery_date,
      notes: form.value.notes
    })
    emit('po-created', created)
  } catch (err) {
    console.error('Failed to create purchase order:', err)
    error.value = errorMessage(err, 'Failed to create purchase order.')
  } finally {
    submitting.value = false
  }
}

const close = () => emit('close')

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  const date = new Date(dateString)
  if (isNaN(date.getTime())) return 'N/A'
  return date.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })
}
</script>

<style scoped>
/* Surface, radius and shadow live in App.vue; only the width differs per modal */
.modal-container {
  max-width: 600px;
}

.item-summary {
  padding-bottom: var(--space-4);
  border-bottom: 1px solid #e2e8f0;
  margin-bottom: var(--space-5);
}

.item-name {
  font-size: 1.25rem;
  font-weight: 700;
  color: #0f172a;
  margin: 0 0 var(--space-3) 0;
}

.summary-grid,
.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: var(--space-4);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.info-item.full-width {
  grid-column: 1 / -1;
}

.info-label,
.form-field label {
  font-size: 0.813rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #64748b;
}

.info-value {
  font-size: 0.938rem;
  color: #0f172a;
  font-weight: 500;
}

.info-value.mono {
  font-family: 'Monaco', 'Courier New', monospace;
}

.info-value.shortage {
  color: #dc2626;
}

.po-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-4);
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.form-field input,
.form-field textarea {
  padding: var(--space-2) var(--space-3);
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 0.938rem;
  font-family: inherit;
  color: #0f172a;
  background: #fff;
}

.form-field input:focus,
.form-field textarea:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
}

.form-field textarea {
  resize: vertical;
}

.error-message {
  padding: var(--space-3);
  border: 1px solid #fecaca;
  background: #fef2f2;
  color: #991b1b;
  border-radius: 6px;
  font-size: 0.875rem;
}

.state-message {
  color: #64748b;
  padding: var(--space-4) 0;
}

.badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 6px;
  font-size: 0.813rem;
  font-weight: 600;
  text-transform: capitalize;
}

.badge.success { background: #dcfce7; color: #166534; }
.badge.info { background: #dbeafe; color: #1e40af; }
.badge.warning { background: #fef3c7; color: #92400e; }
.badge.danger { background: #fecaca; color: #991b1b; }

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
