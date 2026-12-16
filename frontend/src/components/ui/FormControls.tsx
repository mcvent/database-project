import type { InputHTMLAttributes, ReactNode, SelectHTMLAttributes, TextareaHTMLAttributes } from 'react';
import type { SelectOption } from '../../types/dictionary';

interface FieldWrapperProps {
  id: string;
  label: string;
  hint?: string;
  required?: boolean;
  children: ReactNode;
}

function FieldWrapper({ id, label, hint, required = false, children }: FieldWrapperProps) {
  return (
    <div className="form-field">
      <label className="form-label" htmlFor={id}>
        {label}
        {required && <span className="form-required" aria-hidden="true"> *</span>}
      </label>
      {children}
      {hint && <span className="form-hint">{hint}</span>}
    </div>
  );
}

interface TextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  id: string;
  label: string;
  hint?: string;
}

export function TextField({ id, label, hint, required, className = 'form-input', ...rest }: TextFieldProps) {
  return (
    <FieldWrapper id={id} label={label} hint={hint} required={required}>
      <input id={id} className={className} required={required} {...rest} />
    </FieldWrapper>
  );
}

interface SelectFieldProps extends SelectHTMLAttributes<HTMLSelectElement> {
  id: string;
  label: string;
  hint?: string;
  options: SelectOption[];
  placeholder?: string;
}

export function SelectField({ id, label, hint, required, options, placeholder = 'Выберите значение', ...rest }: SelectFieldProps) {
  return (
    <FieldWrapper id={id} label={label} hint={hint} required={required}>
      <select id={id} className="form-input" required={required} {...rest}>
        <option value="">{placeholder}</option>
        {options.map((option) => (
          <option key={option.value} value={option.value} disabled={option.disabled}>
            {option.label}
          </option>
        ))}
      </select>
    </FieldWrapper>
  );
}

interface TextAreaFieldProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  id: string;
  label: string;
  hint?: string;
}

export function TextAreaField({ id, label, hint, required, ...rest }: TextAreaFieldProps) {
  return (
    <FieldWrapper id={id} label={label} hint={hint} required={required}>
      <textarea id={id} className="form-input form-textarea" required={required} rows={3} {...rest} />
    </FieldWrapper>
  );
}
