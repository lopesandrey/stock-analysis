"use client";

import { useState } from "react";
import { X, Trash2, Plus, Loader2 } from "lucide-react";
import type { Portfolio } from "@/types";

type PortfolioSettingsModalProps =
  | {
      mode: "create";
      portfolio?: undefined;
      onClose: () => void;
      onCreate: (data: { name: string; initialCapital: number }) => void;
      isCreating?: boolean;
      onUpdate?: undefined;
      isUpdating?: undefined;
      onDelete?: undefined;
      isDeleting?: undefined;
      onAddFunds?: undefined;
      isAddingFunds?: undefined;
    }
  | {
      mode: "edit";
      portfolio: Portfolio;
      onClose: () => void;
      onCreate?: undefined;
      isCreating?: undefined;
      onUpdate: (data: { name?: string; description?: string }) => void;
      isUpdating?: boolean;
      onDelete: () => void;
      isDeleting?: boolean;
      onAddFunds: (amount: number) => void;
      isAddingFunds?: boolean;
    };

export function PortfolioSettingsModal(props: PortfolioSettingsModalProps) {
  const { mode, onClose } = props;

  // Create mode state
  const [name, setName] = useState(mode === "edit" ? props.portfolio.name : "");
  const [description, setDescription] = useState(
    mode === "edit" ? props.portfolio.description ?? "" : "",
  );
  const [capital, setCapital] = useState("");
  const [fundsAmount, setFundsAmount] = useState("");
  const [confirmDelete, setConfirmDelete] = useState(false);

  const handleCreate = () => {
    if (mode !== "create") return;
    const trimmedName = name.trim();
    const capitalValue = parseFloat(capital);
    if (!trimmedName || isNaN(capitalValue) || capitalValue <= 0) return;
    props.onCreate({ name: trimmedName, initialCapital: capitalValue });
  };

  const handleSave = () => {
    if (mode !== "edit") return;
    const trimmedName = name.trim();
    if (!trimmedName) return;
    const updates: { name?: string; description?: string } = {};
    if (trimmedName !== props.portfolio.name) updates.name = trimmedName;
    if (description !== (props.portfolio.description ?? ""))
      updates.description = description;
    if (Object.keys(updates).length > 0) {
      props.onUpdate(updates);
    } else {
      onClose();
    }
  };

  const handleAddFunds = () => {
    if (mode !== "edit") return;
    const amount = parseFloat(fundsAmount);
    if (isNaN(amount) || amount <= 0) return;
    props.onAddFunds(amount);
    setFundsAmount("");
  };

  const handleDelete = () => {
    if (mode !== "edit") return;
    if (!confirmDelete) {
      setConfirmDelete(true);
      return;
    }
    props.onDelete();
  };

  const formatCurrency = (value: number) =>
    value.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

  const isLoading =
    mode === "create"
      ? props.isCreating
      : props.isUpdating || props.isDeleting || props.isAddingFunds;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* Overlay */}
      <div
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Modal */}
      <div className="relative bg-slate-800 border border-slate-700 rounded-xl shadow-2xl w-full max-w-md mx-4">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-700">
          <h2 className="text-lg font-semibold text-white">
            {mode === "create"
              ? "Nova Carteira"
              : "Configuracoes da Carteira"}
          </h2>
          <button
            onClick={onClose}
            className="p-1 rounded-lg hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="px-6 py-5 space-y-4">
          {/* Name */}
          <div>
            <label className="block text-sm text-slate-400 mb-1">Nome</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Ex: Carteira Principal"
              className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white text-sm placeholder-slate-500 focus:outline-none focus:border-blue-500"
              autoFocus
            />
          </div>

          {mode === "create" ? (
            /* Capital Inicial */
            <div>
              <label className="block text-sm text-slate-400 mb-1">
                Capital Inicial (R$)
              </label>
              <input
                type="number"
                value={capital}
                onChange={(e) => setCapital(e.target.value)}
                placeholder="100000"
                min="0"
                step="1000"
                className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white text-sm placeholder-slate-500 focus:outline-none focus:border-blue-500"
              />
            </div>
          ) : (
            <>
              {/* Description */}
              <div>
                <label className="block text-sm text-slate-400 mb-1">
                  Descricao
                </label>
                <input
                  type="text"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Descricao opcional"
                  className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white text-sm placeholder-slate-500 focus:outline-none focus:border-blue-500"
                />
              </div>

              {/* Add Funds Section */}
              <div className="border-t border-slate-700 pt-4">
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  Adicionar Fundos
                </label>
                <div className="flex gap-2">
                  <input
                    type="number"
                    value={fundsAmount}
                    onChange={(e) => setFundsAmount(e.target.value)}
                    placeholder="10000"
                    min="0"
                    step="1000"
                    className="flex-1 px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white text-sm placeholder-slate-500 focus:outline-none focus:border-blue-500"
                  />
                  <button
                    onClick={handleAddFunds}
                    disabled={
                      !fundsAmount ||
                      parseFloat(fundsAmount) <= 0 ||
                      props.isAddingFunds
                    }
                    className="px-3 py-2 bg-green-600 hover:bg-green-500 disabled:bg-slate-600 disabled:text-slate-500 text-white text-sm rounded-lg transition-colors flex items-center gap-1"
                  >
                    {props.isAddingFunds ? (
                      <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                      <Plus className="w-4 h-4" />
                    )}
                    Adicionar
                  </button>
                </div>
                <p className="text-xs text-slate-500 mt-2">
                  Capital total:{" "}
                  <span className="text-slate-300">
                    {formatCurrency(props.portfolio.initialCapital)}
                  </span>
                </p>
              </div>

              {/* Delete Section */}
              <div className="border-t border-slate-700 pt-4">
                {!confirmDelete ? (
                  <button
                    onClick={handleDelete}
                    disabled={props.isDeleting}
                    className="flex items-center gap-2 text-sm text-red-400 hover:text-red-300 transition-colors"
                  >
                    <Trash2 className="w-4 h-4" />
                    Excluir carteira
                  </button>
                ) : (
                  <div className="flex items-center gap-2">
                    <span className="text-sm text-red-400">Tem certeza?</span>
                    <button
                      onClick={handleDelete}
                      disabled={props.isDeleting}
                      className="px-3 py-1 bg-red-600 hover:bg-red-500 text-white text-sm rounded-lg transition-colors flex items-center gap-1"
                    >
                      {props.isDeleting ? (
                        <Loader2 className="w-3 h-3 animate-spin" />
                      ) : null}
                      Confirmar
                    </button>
                    <button
                      onClick={() => setConfirmDelete(false)}
                      className="px-3 py-1 bg-slate-700 hover:bg-slate-600 text-slate-300 text-sm rounded-lg transition-colors"
                    >
                      Cancelar
                    </button>
                  </div>
                )}
              </div>
            </>
          )}
        </div>

        {/* Footer */}
        <div className="flex justify-end gap-3 px-6 py-4 border-t border-slate-700">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-slate-300 text-sm rounded-lg transition-colors"
          >
            Cancelar
          </button>
          <button
            onClick={mode === "create" ? handleCreate : handleSave}
            disabled={
              isLoading ||
              !name.trim() ||
              (mode === "create" &&
                (!capital || parseFloat(capital) <= 0))
            }
            className="px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:bg-slate-600 disabled:text-slate-500 text-white text-sm rounded-lg transition-colors flex items-center gap-2"
          >
            {isLoading && <Loader2 className="w-4 h-4 animate-spin" />}
            {mode === "create" ? "Criar" : "Salvar"}
          </button>
        </div>
      </div>
    </div>
  );
}
