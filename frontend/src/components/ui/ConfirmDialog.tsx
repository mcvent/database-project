import { Modal } from './Modal';

interface ConfirmDialogProps {
  isOpen: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  isPending?: boolean;
  onConfirm: () => void;
  onClose: () => void;
}

export function ConfirmDialog({
  isOpen,
  title,
  message,
  confirmLabel = 'Подтвердить',
  isPending = false,
  onConfirm,
  onClose,
}: ConfirmDialogProps) {
  return (
    <Modal isOpen={isOpen} title={title} onClose={onClose}>
      <p className="confirm-message">{message}</p>
      <div className="modal-actions">
        <button type="button" className="btn btn--secondary" onClick={onClose} disabled={isPending}>
          Отмена
        </button>
        <button type="button" className="btn btn--danger" onClick={onConfirm} disabled={isPending}>
          {isPending ? 'Выполняется...' : confirmLabel}
        </button>
      </div>
    </Modal>
  );
}
