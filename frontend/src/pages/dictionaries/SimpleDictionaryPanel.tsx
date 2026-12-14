import { useCallback, useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import {
  createDictionaryItem,
  deleteDictionaryItem,
  getDictionaryList,
  updateDictionaryItem,
} from '../../api/dictionaries';
import { ConfirmDialog } from '../../components/ui/ConfirmDialog';
import { DataTable } from '../../components/ui/DataTable';
import type { TableColumn } from '../../components/ui/DataTable';
import { TextField } from '../../components/ui/FormControls';
import { Modal } from '../../components/ui/Modal';
import { useToast } from '../../context/toast-context';
import type { DictionaryItem } from '../../types/dictionary';

interface SimpleDictionaryPanelProps {
  endpoint: 'booking-statuses' | 'positions';
  title: string;
  itemLabel: string;
  hint?: string;
  isAdmin: boolean;
}

export function SimpleDictionaryPanel({ endpoint, title, itemLabel, hint, isAdmin }: SimpleDictionaryPanelProps) {
  const { showError, showSuccess } = useToast();
  const [items, setItems] = useState<DictionaryItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [editing, setEditing] = useState<DictionaryItem | 'new' | null>(null);
  const [deleting, setDeleting] = useState<DictionaryItem | null>(null);
  const [name, setName] = useState('');
  const [isPending, setIsPending] = useState(false);

  const load = useCallback(async () => {
    setIsLoading(true);
    try {
      setItems(await getDictionaryList(endpoint, { limit: 500 }));
    } catch (error) {
      showError(error);
    } finally {
      setIsLoading(false);
    }
  }, [endpoint, showError]);

  useEffect(() => {
    void load();
  }, [load]);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setIsPending(true);
    try {
      if (editing === 'new') {
        await createDictionaryItem(endpoint, name.trim());
        showSuccess(`${itemLabel} добавлена`);
      } else if (editing?.id) {
        await updateDictionaryItem(endpoint, editing.id, name.trim());
        showSuccess(`${itemLabel} обновлена`);
      }
      setEditing(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const handleDelete = async () => {
    if (!deleting?.id) return;
    setIsPending(true);
    try {
      await deleteDictionaryItem(endpoint, deleting.id);
      showSuccess(`${itemLabel} удалена`);
      setDeleting(null);
      await load();
    } catch (error) {
      showError(error);
    } finally {
      setIsPending(false);
    }
  };

  const columns: Array<TableColumn<DictionaryItem>> = [
    ...(isAdmin ? [{ key: 'id', title: 'Код', render: (row: DictionaryItem) => row.id ?? '—' }] : []),
    { key: 'name', title: 'Название', render: (row) => row.name },
    ...(isAdmin
      ? [
          {
            key: 'actions',
            title: 'Действия',
            render: (row: DictionaryItem) => (
              <div className="table-actions">
                <button
                  type="button"
                  className="btn btn--secondary btn--sm"
                  onClick={() => {
                    setName(row.name);
                    setEditing(row);
                  }}
                >
                  Редактировать
                </button>
                <button type="button" className="btn btn--danger-soft btn--sm" onClick={() => setDeleting(row)}>
                  Удалить
                </button>
              </div>
            ),
          },
        ]
      : []),
  ];

  return (
    <div>
      <div className="section-toolbar">
        <div>
          <h2 className="section-toolbar__title">{title}</h2>
          {hint && <p className="form-hint">{hint}</p>}
        </div>
        {isAdmin && (
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => {
              setName('');
              setEditing('new');
            }}
          >
            Добавить запись
          </button>
        )}
      </div>
      <DataTable columns={columns} rows={items} rowKey={(row, index) => row.id ?? index} isLoading={isLoading} />

      <Modal isOpen={editing !== null} title={editing === 'new' ? `Новая запись: ${title.toLowerCase()}` : 'Редактирование записи'} onClose={() => setEditing(null)}>
        <form onSubmit={(event) => void handleSubmit(event)}>
          <TextField id="dict-name" label="Название" required maxLength={100} value={name} onChange={(e) => setName(e.target.value)} />
          <div className="modal-actions">
            <button type="button" className="btn btn--secondary" onClick={() => setEditing(null)} disabled={isPending}>Отмена</button>
            <button type="submit" className="btn btn--primary" disabled={isPending}>{isPending ? 'Сохранение...' : 'Сохранить'}</button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={deleting !== null}
        title="Удаление записи"
        message={`Удалить «${deleting?.name}»? Если на запись есть ссылки в операционных данных, удаление будет заблокировано.`}
        confirmLabel="Удалить"
        isPending={isPending}
        onConfirm={() => void handleDelete()}
        onClose={() => setDeleting(null)}
      />
    </div>
  );
}
